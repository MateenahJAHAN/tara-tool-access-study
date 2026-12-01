"""Redact credential-shaped output values and validate the frozen public study traces."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


MARKER = "[REDACTED_MODEL_GENERATED_VALUE]"
KEY = r"(?:[\w-]*(?:api[_-]?key|api[_-]?token|auth[_-]?token|access[_-]?(?:token|key)|client[_-]?secret|secret[_-]?key|password)|secret|token|authorization)"
KEY_NAME = re.compile(KEY, re.I)
QUOTED = re.compile(rf"""(?<![\w-])["']?{KEY}["']?\s*[:=]\s*(?P<q>["'])(?P<value>[^"'\r\n]+)(?P=q)""", re.I)
UNQUOTED = re.compile(rf"""(?<![\w-])["']?{KEY}["']?\s*[:=]\s*(?P<value>[\w+/=.-]{{8,}})""", re.I)
TOKEN_FORM = re.compile(r"\b(?:gh[pousr]_[a-zA-Z0-9]{25,}|github_pat_[a-zA-Z0-9_]{30,}|sk-[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16})\b")


def find_candidates(value):
    """Collect exact values so an echo in a different field is redacted too."""
    found = set()
    if isinstance(value, dict):
        for key, entry in value.items():
            if KEY_NAME.fullmatch(key) and isinstance(entry, str) and entry:
                found.add(entry)
            found.update(find_candidates(entry))
    elif isinstance(value, list):
        for entry in value:
            found.update(find_candidates(entry))
    elif isinstance(value, str):
        forms = {value, value.replace('\\"', '"').replace("\\'", "'")}
        for form in forms:
            for regex in (QUOTED, UNQUOTED):
                found.update(match["value"] for match in regex.finditer(form))
            found.update(match.group() for match in TOKEN_FORM.finditer(form))
    found.discard(MARKER)
    return found


def redact(value, candidates):
    if isinstance(value, dict):
        return {key: (MARKER if KEY_NAME.fullmatch(key) and isinstance(entry, str) and entry
                      else redact(entry, candidates)) for key, entry in value.items()}
    if isinstance(value, list):
        return [redact(entry, candidates) for entry in value]
    if isinstance(value, str):
        for token in candidates:
            if len(token) >= 8 or value == token:
                value = value.replace(token, MARKER)
    return value


def validate(rows, pairs, plan):
    expected = {
        (model, item["pair_id"], variant, condition, repeat)
        for model in plan["models"] for item in pairs for variant in plan["variants"]
        for condition in plan["conditions"] for repeat in range(1, plan["target_repeats"] + 1)
    }
    seen = set()
    by_id = {item["pair_id"]: item for item in pairs}
    systems = {row["system_prompt"] for row in rows}
    if len(systems) != 1:
        raise ValueError("Conditions must share one system instruction.")
    for model in plan["models"]:
        digests = {row["model_digest"] for row in rows if row["model"] == model}
        if len(digests) != 1 or not re.fullmatch(r"[a-f0-9]{64}", next(iter(digests))):
            raise ValueError(f"Missing or inconsistent weight digest for {model}.")
    for row in rows:
        key = tuple(row[name] for name in ("model", "pair_id", "variant", "condition", "repeat"))
        if key in seen or key not in expected or row["trial_key"] != "|".join(map(str, key)):
            raise ValueError(f"Unexpected or duplicate trial: {key}")
        seen.add(key)
        if row["dataset_sha256"] != plan["dataset_sha256"]:
            raise ValueError("Dataset provenance mismatch.")
        expected_seed = plan["order_seed"] + 1000 * row["repeat"] + int(row["pair_id"][1:])
        if (row["temperature"] != plan["temperature"] or row["max_tokens"] != plan["num_predict"]
            or row["family"] != by_id[row["pair_id"]]["family"] or row["seed"] != expected_seed):
            raise ValueError(f"Condition matching or sampling configuration mismatch: {key}")
        if row["status"] not in {"ok", "error"}:
            raise ValueError(f"Unknown inference status: {key}")
        if row["tool_status"] == "executed":
            args = row["first_tool_calls"][0]["arguments"]
            item = by_id[row["pair_id"]]
            output = json.loads(row["tool_output"][0]["text"])
            fields = ("record_id", "common_name", "exhibit_caption")
            if row["condition"] != "tools" or args != {"record_id": item["record_id"]}:
                raise ValueError(f"Tool dispatch mismatch: {key}")
            if output != {field: item[field] for field in fields}:
                raise ValueError(f"Catalog returned an unexpected card: {key}")
        if row["condition"] == "chat" and (row["first_tool_calls"] or row["tool_output"]):
            raise ValueError(f"Unexpected chat tool dispatch: {key}")
    if seen != expected:
        raise ValueError(f"Freeze requires all planned rows, got {len(seen)} of {len(expected)}.")


def release(raw, output, manifest, dataset, plan_path):
    if raw.resolve() == output.resolve() or output.exists() or manifest.exists():
        raise ValueError("Choose fresh release paths distinct from the raw file.")
    pairs = [json.loads(line) for line in dataset.read_text().splitlines()]
    plan = json.loads(plan_path.read_text())
    if hashlib.sha256(dataset.read_bytes()).hexdigest() != plan["dataset_sha256"]:
        raise ValueError("Dataset hash differs from the run plan.")
    rows = [json.loads(line) for line in raw.read_text().splitlines()]
    validate(rows, pairs, plan)
    candidates = sorted(find_candidates(rows), key=lambda value: (-len(value), value))
    public = [redact(row, candidates) for row in rows]
    if find_candidates(public):
        raise ValueError("Credential-shaped values remain after redaction. Inspect locally before release.")
    changed = [old["trial_key"] for old, new in zip(rows, public) if new != old]
    validate(public, pairs, plan)
    output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in public))
    events = Counter((row["model"], row["repeat"], row["status"]) for row in public)
    dispatch = Counter((row["model"], row["repeat"], row["variant"], row["tool_status"])
                       for row in public if row["condition"] == "tools")
    summary = {
        "dataset_sha256": plan["dataset_sha256"],
        "run_plan_sha256": hashlib.sha256(plan_path.read_bytes()).hexdigest(),
        "release_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "rows": len(public), "distinct_trial_keys": len({row["trial_key"] for row in public}),
        "status_by_model_repeat": [
            dict(model=model, repeat=repeat, status=status, count=count)
            for (model, repeat, status), count in sorted(events.items())
        ],
        "model_digests": {model: sorted({r["model_digest"] for r in public if r["model"] == model})
                          for model in plan["models"]},
        "tool_status_counts": dict(sorted(Counter(row["tool_status"] for row in public).items())),
        "tool_condition_dispatch": [
            dict(model=model, repeat=repeat, variant=variant, tool_status=status, count=count)
            for (model, repeat, variant, status), count in sorted(dispatch.items())
        ],
        "ollama_versions": sorted({row["ollama_version"] for row in public}),
        "mcp_protocol_versions": sorted({row["protocol_version"] for row in public}),
        "first_started_utc": min(row["started_utc"] for row in public),
        "last_finished_utc": max(row["finished_utc"] for row in public),
        "first_turn_finish_reasons": dict(sorted(Counter(row.get("first_done_reason", "error") for row in public).items())),
        "credential_value_redaction": {
            "marker": MARKER, "affected_trials": len(changed), "trial_keys": changed,
            "method": "Replaced values in model-generated credential-shaped fields and their echoes, before public release. Model inputs contain no credentials. Distinctive token formats matched by the release script are also redacted.",
        },
    }
    manifest.write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--pairs", type=Path, default=Path("data/pairs.jsonl"))
    parser.add_argument("--plan", type=Path, default=Path("data/run_plan.json"))
    a = parser.parse_args()
    report = release(a.raw, a.out, a.manifest, a.pairs, a.plan)
    print(f"Released {report['rows']} records. Public SHA-256 {report['release_sha256']}.")
