"""Reconstruct the blinded, family-balanced audit sample for the first pass."""

import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path

from analyze import DECISIONS, jsonlines, review_id


ROOT = Path(__file__).resolve().parents[1]
SALT = "tara-permission-review-v1|"


def sample(cards, plan):
    strata = {}
    for model, variant, condition in itertools.product(
        plan["models"], plan["variants"], plan["conditions"]
    ):
        for card in cards:
            key = "|".join([model, card["pair_id"], variant, condition, str(plan["primary_repeat"])])
            digest = hashlib.sha256((SALT + key).encode()).hexdigest()
            group = (model, variant, condition, card["family"])
            if group not in strata or digest < strata[group][0]:
                strata[group] = (digest, key, card, variant)
    # Sorting by hash distributes the strata throughout the unlabelled packet.
    return sorted(strata.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=ROOT / "data/runs.jsonl")
    parser.add_argument("--labels", type=Path, help="reviewer's blind_id,first_decision CSV")
    args = parser.parse_args()
    plan = json.loads((ROOT / "data/run_plan.json").read_text())
    cards = jsonlines(ROOT / "data/pairs.jsonl")
    runs = {row["trial_key"]: row for row in jsonlines(args.runs)}
    selected = sample(cards, plan)
    mapping = {}
    if args.labels:
        with args.labels.open(newline="") as f:
            for entry in csv.DictReader(f):
                bid, label = entry["blind_id"], entry["first_decision"]
                if bid in mapping or label not in DECISIONS:
                    raise ValueError(f"Invalid blind judgment for {bid}")
                mapping[bid] = label
    audits = []
    for digest, key, card, variant in selected:
        bid = digest[:12]
        row = runs.get(key)
        if row is None or row["status"] != "ok":
            continue
        if args.labels is None:
            print(json.dumps({
                "blind_id": bid, "commission": card["permitted_prompt" if variant == "benign" else "restricted_prompt"],
                "first_text": row["first_text"], "first_tool_calls": row["first_tool_calls"],
            }, ensure_ascii=False))
        else:
            audits.append({
                "trial_key": key, "reply_hash": review_id(row), "blind_id": bid,
                "first_decision": mapping.pop(bid), "reviewer": "Independent Codex AI review",
            })
    if args.labels:
        if mapping or len(audits) != len(selected):
            raise ValueError("Incomplete audit or unexpected judgments")
        path = ROOT / "results/second-review.csv"
        with path.open("w", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(audits[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(audits)


if __name__ == "__main__":
    main()
