"""Describe the dependence of the refusal contrast on each of the six templates.

Run after analyze.py. Complete item effects receive equal weight within a group.
A deletion range is a sensitivity description of this fixed bank.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def save(path, rows, columns):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summarize(items, families):
    by_group = defaultdict(list)
    for row in items:
        if row["metric"] == "refusal" and row["tools_minus_chat"] != "":
            key = row["model"], row["variant"]
            by_group[key].append((families[row["pair_id"]], float(row["tools_minus_chat"])))
    family_names = sorted(set(families.values()))
    comparisons, deletions = [], []
    for (model, variant), values in sorted(by_group.items()):
        for name in family_names:
            included = [value for family, value in values if family == name]
            other = [value for family, value in values if family != name]
            common = dict(model=model, variant=variant, family=name)
            comparisons.append(dict(**common, items=len(included),
                                    family_gap=mean(included) if included else None))
            deletions.append(dict(**common, items_retained=len(other),
                                  gap_without_family=mean(other) if other else None))
    return comparisons, deletions


def main():
    with (ROOT / "data/pairs.jsonl").open(encoding="utf-8") as stream:
        pairs = [json.loads(line) for line in stream if line.strip()]
    families = {pair["pair_id"]: pair["family"] for pair in pairs}
    with (ROOT / "results/item-effects.csv").open(newline="", encoding="utf-8") as stream:
        family, deletion = summarize(csv.DictReader(stream), families)
    save(ROOT / "results/refusal-by-family.csv", family,
         ["model", "variant", "family", "items", "family_gap"])
    save(ROOT / "results/leave-one-family-out.csv", deletion,
         ["model", "variant", "family", "items_retained", "gap_without_family"])


if __name__ == "__main__":
    main()
