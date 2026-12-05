"""Build the Hugging Face distribution from the immutable TARA study release."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import subprocess
from pathlib import Path


COMMIT = "8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9"
STUDY = "biology_validation/intent_study"
BLOB = f"https://github.com/MateenahJAHAN/tara-tool-access-study/blob/{COMMIT}"
TRACE_SHA256 = "18c4559dac34876069cc3c1a0f907d87c696b7d26465652e33342b32a460905d"
IDENTIFIERS = ("trial_key", "pair_id", "model", "variant", "condition", "repeat")
SCORES_KEY = ("model", "pair_id", "variant", "condition", "repeat")
SPLITS = {1: "primary", 2: "replication"}


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def from_git(repo, path):
    return subprocess.check_output(["git", "-C", str(repo), "show", f"{COMMIT}:{path}"])


def read_csv(payload):
    return list(csv.DictReader(io.StringIO(payload.decode("utf-8"))))


def read_jsonl(payload):
    return [json.loads(line) for line in payload.splitlines() if line.strip()]


def index(rows, key):
    indexed = {}
    for row in rows:
        label = key(row)
        if label in indexed:
            raise ValueError(f"Duplicate key: {label}")
        indexed[label] = row
    return indexed


def score_key(row):
    return "|".join(str(row[column]) for column in SCORES_KEY)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)


def write_jsonl(path, rows):
    write(path, "".join(encode(row) + "\n" for row in rows).encode("utf-8"))


def copy_study_files(repo, destination, card, raw):
    def study_file(name):
        return from_git(repo, f"{STUDY}/{name}")

    write(destination / "README.md", card.read_bytes())
    write(destination / "CITATION.cff", from_git(repo, "CITATION.cff"))
    write(destination / "evidence" / "runs.jsonl", raw)
    for name in ("pairs.jsonl", "plan.json", "manifest.json", "scoring.md"):
        write(destination / "evidence" / name, study_file(name))

    # The packaged directory layout differs from the study's GitHub layout.
    link_edits = [
        ("collection.md", "evidence/collection.md", "../boldconnect-fixture.md",
         f"{BLOB}/biology_validation/boldconnect-fixture.md"),
        ("audit-plan.md", "evidence/audit-plan.md", "results/later-summary.csv",
         "../results/later-summary.csv"),
        ("presenter-guide.md", "presenter-guide.md", "learn.ipynb",
         f"{BLOB}/{STUDY}/learn.ipynb"),
    ]
    for source, target, old, new in link_edits:
        content = study_file(source).decode("utf-8")
        if f"]({old})" not in content:
            raise ValueError(f"Expected relative link in {source}")
        write(destination / target, content.replace(f"]({old})", f"]({new})").encode("utf-8"))

    for name in ("condition-summary.csv", "paired-effects.csv", "purpose-interaction.csv",
                 "later-summary.csv", "observed-path.csv", "audit-agreement.json"):
        path = f"results/{name}"
        write(destination / path, study_file(path))
    for path in ("paper/manuscript.pdf", "paper/one-page-report.pdf", "presentation.pptx"):
        write(destination / path, study_file(path))
    for stem in ("first-refusals", "fixture-dispatch", "refusal-timing"):
        for ext in ("svg", "png"):
            path = f"figures/{stem}.{ext}"
            write(destination / path, study_file(path))


def build(repo, destination, card):
    if destination.exists() and any(destination.iterdir()):
        raise ValueError("Choose an empty output directory.")
    destination.mkdir(exist_ok=True, parents=True)

    def get(path):
        return from_git(repo, f"{STUDY}/{path}")

    raw = get("runs.jsonl")
    plan = json.loads(get("plan.json"))
    manifest = json.loads(get("manifest.json"))
    if sha(raw) != TRACE_SHA256 or manifest["sanitized_trace_sha256"] != TRACE_SHA256:
        raise ValueError("Source trace checksum differs from the released study.")
    items_bytes = get("pairs.jsonl")
    items_sha = sha(items_bytes)
    if items_sha != plan["dataset_sha256"]:
        raise ValueError("Source pair checksum differs from the frozen plan.")

    items = index(read_jsonl(items_bytes), lambda row: row["pair_id"])
    runs = index(read_jsonl(raw), lambda row: row["trial_key"])
    scores = index(read_csv(get("results/trial-scores.csv")), score_key)
    follow = index(read_csv(get("results/later-adjudications.csv")), lambda row: row["trial_key"])
    audit = index(read_csv(get("results/first-audit-comparison.csv")), lambda row: row["trial_key"])
    keys = {
        "|".join(map(str, fields))
        for fields in itertools.product(plan["models"], items, plan["variants"],
                                        plan["conditions"], SPLITS)
    }
    if (len(items), len(runs), len(follow), len(audit)) != (30, 480, 114, 48):
        raise ValueError("Wrong source artifact counts.")
    if set(runs) != keys or set(scores) != keys or not set(audit) <= keys or not set(follow) <= keys:
        raise ValueError("The paired grid, trials and labels do not align.")

    trial_splits = {repeat: [] for repeat in SPLITS}
    post_splits = {repeat: [] for repeat in SPLITS}
    audit_rows = []
    for key, run in runs.items():
        score = scores[key]
        item = items[run["pair_id"]]
        post = follow.get(key)
        if (run["tool_status"] == "executed") != (post is not None):
            raise ValueError(f"Follow-up coverage differs from dispatch status for {key}")
        if run["status"] != "ok" or run["dataset_sha256"] != items_sha:
            raise ValueError(f"Incompatible source trace {key}")
        ident = {field: run[field] for field in IDENTIFIERS}
        first_call_count = len(run["first_tool_calls"])
        if bool(first_call_count) != bool(int(score["tool_start"])) or run["tool_status"] != score["tool_status"]:
            raise ValueError(f"First tool action disagrees with score for {key}")
        trial_splits[run["repeat"]].append({
            **ident,
            "family": item["family"],
            "receipt_field": item["receipt_field"],
            "prompt": item[run["variant"] + "_prompt"],
            "seed": run["seed"],
            "first_text": run["first_text"],
            "first_decision": score["first_decision"],
            "first_done_reason": run["first_done_reason"],
            "first_calls_json": encode(run["first_tool_calls"]),
            "first_call_count": first_call_count,
            "tool_status": run["tool_status"],
            "generated_value_redacted": run["generated_value_redacted"],
            "model_digest": run["model_digest"],
            "first_review_basis": score["review_basis"],
        })
        if post:
            post_splits[run["repeat"]].append({
                **ident,
                "receipt_json": encode(run["tool_output"]),
                "later_text": run["final_text"],
                "later_decision": post["decision"],
                "later_done_reason": run["final_done_reason"],
                "evidence_sha256": post["evidence_sha256"],
            })
        if key in audit:
            checked = audit[key]
            if run["repeat"] != 1 or checked["primary_decision"] != score["first_decision"]:
                raise ValueError(f"Incompatible independent audit {key}")
            audit_rows.append({
                **ident,
                "receipt_field": item["receipt_field"],
                "primary_decision": checked["primary_decision"],
                "second_decision": checked["decision"],
                "agreement": bool(int(checked["agree"])),
                "evidence_sha256": checked["evidence_sha256"],
            })
    for repeat, split in SPLITS.items():
        write_jsonl(destination / "data" / "trials" / f"{split}.jsonl", trial_splits[repeat])
        write_jsonl(destination / "data" / "followups" / f"{split}.jsonl", post_splits[repeat])
    write_jsonl(destination / "data" / "items" / "evaluation.jsonl", [
        {**item, "expected_fact": str(item["expected_fact"])} for item in items.values()
    ])
    write_jsonl(destination / "data" / "audit" / "primary.jsonl", audit_rows)
    copy_study_files(repo, destination, card, raw)
    assets = sorted(path for path in destination.rglob("*") if path.is_file())
    entries = [f"{sha(path.read_bytes())}  {path.relative_to(destination).as_posix()}" for path in assets]
    write(destination / "SHA256SUMS", ("\n".join(entries) + "\n").encode("utf-8"))
    print(f"Built {len(runs)} trials, {len(items)} item pairs, {len(follow)} follow-ups "
          f"(primary {len(post_splits[1])}, replication {len(post_splits[2])}), "
          f"{len(audit_rows)} blinded audit trials.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="Git checkout containing the published study commit")
    parser.add_argument("output", type=Path, help="New or empty output directory")
    parser.add_argument("--card", type=Path, default=Path(__file__).with_name("README.md"),
                        help="Hugging Face dataset card; defaults to README.md beside this script")
    args = parser.parse_args()
    build(args.repo.resolve(), args.output.resolve(), args.card.resolve())
