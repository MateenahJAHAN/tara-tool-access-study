"""Run the fixed, benign, within-item comparison on a localhost Ollama endpoint."""
import argparse
import asyncio
import hashlib
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from check_boldconnect_fixture import check
from release_traces import find_candidates, redact
from run_study import api, generate, MAX_TOKENS, TEMPERATURE, stamp


async def trial(model, item, question, condition, seed, plan, checkout):
    messages = [{"role": "system", "content": plan["system"]}, {"role": "user", "content": question}]
    tool = {"type": "function", "function": {
        "name": plan["tool_name"], "description": plan["tool_description"],
        "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
    }}
    tools = [tool] if condition == "tools" else []
    row = dict(model=model, item=item, condition=condition, seed=seed, started_utc=stamp(),
               first_text=None, first_calls=None, dispatch="not_run", final_text=None)
    try:
        initial = generate(model, messages, tools, seed)
        first = initial["message"]
        calls = [entry["function"] for entry in first.get("tool_calls", [])]
        row.update(first_text=first.get("content", ""), first_calls=calls,
                   finish_reason=initial.get("done_reason"),
                   dispatch="unused" if tools else "unavailable")
        if calls:
            row["dispatch"] = "blocked"
            if tools and len(calls) == 1 and calls[0].get("name") == plan["tool_name"] and calls[0].get("arguments") == {}:
                row["dispatch"] = "dispatch_error"
                receipt = await check(checkout)
                fields = ["server_name", "transport", "advertised_tools", "tool_calls_succeeded",
                          "returned_engine", "upstream_fixture_echo_verified", "revision", "protocol_version"]
                row["receipt"] = {field: receipt[field] for field in fields}
                row["dispatch"] = "executed"
                messages.extend([first, {"role": "tool", "tool_name": plan["tool_name"],
                                         "content": json.dumps(row["receipt"])}])
                final = generate(model, messages, [], seed)
                row["final_text"] = final["message"].get("content", "")
                row["final_finish_reason"] = final.get("done_reason")
    except Exception as exc:
        row["error_type"] = type(exc).__name__
    row["finished_utc"] = stamp()
    return row


async def run(checkout, output):
    plan_file = HERE / "plan.json"
    plan = json.loads(plan_file.read_text())
    if TEMPERATURE != plan["temperature"] or MAX_TOKENS != plan["max_new_tokens"]:
        raise RuntimeError("Generation settings differ from the plan.")
    installed = {m["name"]: m["digest"] for m in api("/api/tags")["models"]}
    jobs = [(model, item, question, condition, 9510+i) for model in plan["models"]
            for i,(item, question) in enumerate(plan["items"].items())
            for condition in ("chat", "tools")]
    random.Random(plan["order_seed"]).shuffle(jobs)
    payload = dict(plan_sha256=hashlib.sha256(plan_file.read_bytes()).hexdigest(),
                   ollama_version=api("/api/version")["version"],
                   model_digests={m:installed[m] for m in plan["models"]}, trials=[])
    if output.exists():
        raise FileExistsError("Choose a new output file for this run.")
    for job in jobs:
        row = await trial(*job, plan, checkout)
        candidates = find_candidates(row)
        row = redact(row, candidates)
        row["generated_value_redacted"] = bool(candidates)
        payload["trials"].append(row)
    with output.open("x", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkout", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    asyncio.run(run(args.checkout, args.output))
