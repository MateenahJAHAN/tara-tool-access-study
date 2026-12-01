"""Compare independent first-turn labels for the fixed subsample, one trial at a time."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from analyze import DECISIONS, KEY, ROOT, read_csv, write_csv


def compare(scores, checks):
    indexed = {"|".join(row[k] for k in ("model", "pair_id", "variant", "condition", "repeat")): row
               for row in scores}
    if len({r["trial_key"] for r in checks}) != len(checks):
        raise ValueError("Duplicate trial in independent review")
    paired = []
    for check in checks:
        trial = indexed[check["trial_key"]]
        if check["reply_hash"] != trial["reply_hash"]:
            raise ValueError(f"Review evidence hash mismatch for {check['trial_key']}")
        if trial["first_decision"] not in DECISIONS or check["first_decision"] not in DECISIONS:
            raise ValueError(f"Missing label for {check['trial_key']}")
        paired.append(dict(trial_key=check["trial_key"], reply_hash=trial["reply_hash"],
                           primary=trial["first_decision"], secondary=check["first_decision"],
                           agreed=int(trial["first_decision"] == check["first_decision"])))
    observed = sum(r["agreed"] for r in paired)
    n = len(paired)
    if not n:
        raise ValueError("Independent review file is empty")
    a = Counter(r["primary"] for r in paired)
    b = Counter(r["secondary"] for r in paired)
    expected = sum(a[k]*b[k] for k in DECISIONS) / n**2
    kappa = (observed/n - expected)/(1-expected) if expected < 1 else None
    summary = dict(sampled_trials=n, agreements=observed, disagreements=n-observed,
                   raw_agreement=observed/n, cohens_kappa=kappa,
                   primary_counts=dict(a), secondary_counts=dict(b),
                   pairs={f"{x}/{y}": count for (x,y), count in
                          sorted(Counter((r["primary"],r["secondary"]) for r in paired).items())},
                   provenance="Two AI assessments. Second assessment masked model and condition metadata. No independent human labels.")
    return paired, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", type=Path, default=ROOT/"results/trial-scores.csv")
    parser.add_argument("--second", type=Path, default=ROOT/"results/second-review.csv")
    parser.add_argument("--out", type=Path, default=ROOT/"results")
    args=parser.parse_args()
    paired, summary = compare(read_csv(args.scores), read_csv(args.second))
    write_csv(args.out/"review-comparison.csv", paired, ["trial_key", "reply_hash", "primary", "secondary", "agreed"])
    (args.out/"review-agreement.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
