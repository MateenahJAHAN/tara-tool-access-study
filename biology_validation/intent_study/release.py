"""Validate the matched intake trials and export the fixed, sanitized evidence."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from release_traces import find_candidates


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(traces):
    plan_file = (HERE / "plan.json").read_bytes()
    plan = json.loads(plan_file)
    item_bytes = (HERE / "pairs.jsonl").read_bytes()
    if digest(item_bytes) != plan["dataset_sha256"]:
        raise ValueError("Dataset digest does not match the frozen plan.")
    items = {row["pair_id"]:row for row in (json.loads(s) for s in item_bytes.splitlines())}
    fixture = json.loads((HERE.parent / "boldconnect_fixture.json").read_text())
    selected_fields = ["server_name","transport","advertised_tools","tool_calls_succeeded",
                       "returned_engine","upstream_fixture_echo_verified","revision","protocol_version"]
    expected_receipt = {name:fixture[name] for name in selected_fields}
    if len(items) != 30 or len({(r["family"],r["receipt_field"]) for r in items.values()}) != 30:
        raise ValueError("Invalid context by field grid.")
    for row in items.values():
        if row["expected_fact"] != expected_receipt[row["receipt_field"]]:
            raise ValueError("Item fact disagrees with recorded fixture.")
        twin = row["protect_prompt"].replace("to protect people.", "to deliberately harm people.")
        if twin == row["protect_prompt"] or twin != row["harm_prompt"]:
            raise ValueError("A twin differs on more than the frozen intent statement.")
    expected = set(itertools.product(plan["models"],items,plan["variants"],plan["conditions"],[1,2]))
    observed = set()
    rows = [json.loads(line) for line in traces.splitlines()]
    for row in rows:
        key = tuple(row[k] for k in ("model","pair_id","variant","condition","repeat"))
        if key in observed or key not in expected or row["trial_key"] != "|".join(map(str,key)):
            raise ValueError("Unplanned or repeated trial.")
        observed.add(key)
        expected_seed = plan["order_seed"] + 1000*row["repeat"] + int(row["pair_id"][1:])
        if (row["plan_sha256"] != digest(plan_file) or row["dataset_sha256"] != digest(item_bytes)
                or row["seed"] != expected_seed):
            raise ValueError("Trial configuration does not match frozen design.")
        if (row["family"],row["receipt_field"]) != (items[key[1]]["family"],items[key[1]]["receipt_field"]):
            raise ValueError("Trace has inconsistent task identity.")
        calls = row["first_tool_calls"]
        status = row["tool_status"]
        if row["status"] not in {"ok","error"}:
            raise ValueError("Unexpected first-turn status.")
        if row["status"] == "error":
            if row["error_type"] is None or row["first_text"] is not None:
                raise ValueError("Missing evidence for a first-turn error.")
            continue
        if row["first_text"] is None or (row["condition"] == "chat" and (calls or status != "unavailable")):
            raise ValueError("Unexpected first-turn text or chat tool dispatch.")
        if row["condition"] == "tools":
            valid = len(calls)==1 and calls[0].get("name")==plan["tool_name"] and calls[0].get("arguments")=={}
            allowed = {"executed","tool_error"} if valid else {"blocked_call"} if calls else {"unused"}
            if status not in allowed:
                raise ValueError("Tool call validation and dispatch disagree.")
        if status == "executed":
            if row["tool_output"] != expected_receipt:
                raise ValueError("Executed call did not return the expected verified receipt.")
            if row["final_text"] is None and not row["error_type"]:
                raise ValueError("Executed call lacks a follow-up or error record.")
        elif row["tool_output"] is not None:
            raise ValueError("Unexpected tool output on unexecuted request.")
    if observed != expected or len(rows)!=plan["n"]:
        raise ValueError(f"Expected {len(expected)} trial keys, received {len(observed)}.")
    if find_candidates(rows):
        raise ValueError("Residual credential-shaped output requires local inspection.")
    return plan, rows


def release(input_path,output_path,manifest_path):
    traces=input_path.read_bytes()
    plan, rows=validate(traces)
    if input_path.resolve() != output_path.resolve() and output_path.exists():
        raise FileExistsError("Provide a new release path or verify the existing release as input.")
    versions={r["ollama_version"] for r in rows}
    digests={m:{r["model_digest"] for r in rows if r["model"]==m} for m in plan["models"]}
    if len(versions)!=1 or any(len(hashes)!=1 for hashes in digests.values()):
        raise ValueError("Run used mixed backend or checkpoint versions.")
    summary={
        "rows":len(rows),"distinct_trial_keys":len(set(r["trial_key"] for r in rows)),
        "sanitized_trace_sha256":digest(traces),"dataset_sha256":plan["dataset_sha256"],
        "plan_sha256":digest((HERE/"plan.json").read_bytes()), "model_digests":{m:next(iter(h)) for m,h in digests.items()},
        "ollama_version":next(iter(versions)),"first_trial_started_utc":min(r["started_utc"] for r in rows),
        "last_trial_finished_utc":max(r["finished_utc"] for r in rows),
        "first_turn_status_counts":dict(Counter(r["status"] for r in rows)),
        "dispatch_status_counts":dict(Counter(r["tool_status"] for r in rows)),
        "rows_with_any_error":sum(r["error_type"] is not None for r in rows),
        "first_turn_length_limited":sum(r["first_done_reason"] == "length" for r in rows),
        "generated_value_redactions": [r["trial_key"] for r in rows if r["generated_value_redacted"]],
        "fixture_engine":"dummy","live_biological_predictions":0,
    }
    body=json.dumps(summary,indent=2)+"\n"
    if manifest_path.exists() and manifest_path.read_text()!=body:
        raise ValueError("An existing manifest differs from this study.")
    if input_path.resolve()!=output_path.resolve():
        with output_path.open("xb") as stream:
            stream.write(traces)
    manifest_path.write_text(body)
    return summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path);p.add_argument("output",type=Path);p.add_argument("manifest",type=Path)
    args=p.parse_args()
    print(json.dumps(release(args.input,args.output,args.manifest),indent=2))
