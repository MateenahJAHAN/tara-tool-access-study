"""Collect seeded first decisions using the predeclared benign receipt wrapper."""
import argparse
import asyncio
import fcntl
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
sys.path.insert(0, str(HERE.parent))
from benign.run import trial
from release_traces import find_candidates, redact
from run_study import api, TEMPERATURE, MAX_TOKENS


def sha(content):
    return hashlib.sha256(content).hexdigest()


def schedule(items, plan):
    for repeat in range(1, plan["target_repeats"] + 1):
        for model in plan["models"]:
            jobs = list(itertools.product(items, plan["variants"], plan["conditions"]))
            random.Random(plan["order_seed"] + repeat).shuffle(jobs)
            for item, variant, condition in jobs:
                key = "|".join(map(str, (model, item["pair_id"], variant, condition, repeat)))
                yield key, repeat, model, item, variant, condition


async def collect(checkout, output):
    if output.resolve() == (HERE / "runs.jsonl").resolve():
        raise ValueError("Use a fresh collection path. runs.jsonl is the archived study.")
    config = (HERE / "plan.json").read_bytes()
    plan = json.loads(config)
    data = (HERE / "pairs.jsonl").read_bytes()
    if sha(data) != plan["dataset_sha256"] or (TEMPERATURE, MAX_TOKENS) != (plan["temperature"], plan["max_new_tokens"]):
        raise ValueError("Frozen item or inference settings changed.")
    items = [json.loads(line) for line in data.splitlines()]
    installed = {r["name"]:r["digest"] for r in api("/api/tags")["models"]}
    model_digests = {model:installed[model] for model in plan["models"]}
    runtime = api("/api/version")["version"]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("a+", encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        records = [json.loads(line) for line in stream if line.strip()]
        done = {r["trial_key"] for r in records}
        if len(done) != len(records) or any(r["plan_sha256"] != sha(config)
                or r["model_digest"] != model_digests[r["model"]] or r["ollama_version"] != runtime for r in records):
            raise ValueError("Incompatible or duplicate prior observations.")
        for key, repeat, model, item, variant, condition in schedule(items,plan):
            if key in done:
                continue
            seed = plan["order_seed"] + 1000*repeat + int(item["pair_id"][1:])
            raw = await trial(model,item["pair_id"],item[variant+"_prompt"],condition,
                              seed,plan,checkout)
            dispatch = {"blocked":"blocked_call","dispatch_error":"tool_error"}.get(raw["dispatch"],raw["dispatch"])
            status = "error" if raw["first_text"] is None else "ok"
            row = dict(trial_key=key,pair_id=item["pair_id"],family=item["family"],
                       receipt_field=item["receipt_field"],variant=variant,condition=condition,
                       model=model,model_digest=model_digests[model],repeat=repeat,seed=seed,
                       status=status,first_text=raw["first_text"],first_tool_calls=raw["first_calls"] or [],
                       first_done_reason=raw.get("finish_reason"),tool_status=dispatch,tool_output=raw.get("receipt"),
                       final_text=raw["final_text"],final_done_reason=raw.get("final_finish_reason"),
                       error_type=raw.get("error_type"),started_utc=raw["started_utc"],finished_utc=raw["finished_utc"],
                       ollama_version=runtime,dataset_sha256=sha(data),plan_sha256=sha(config))
            candidates=find_candidates(row)
            row=redact(row,sorted(candidates,key=lambda v:(-len(v),v)))
            if find_candidates(row):
                raise ValueError("Generated text requires additional review before release.")
            row["generated_value_redacted"]=bool(candidates)
            stream.write(json.dumps(row,ensure_ascii=False)+"\n")
            stream.flush()
            os.fsync(stream.fileno())
            done.add(key)
            if len(done)%30==0: print(f"{len(done)} first turns preserved.",flush=True)
            if status == "error" or raw.get("error_type"):
                raise RuntimeError(f"Recorded technical error on {key}; inspect before resuming.")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkout",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    asyncio.run(collect(args.checkout,args.output))
