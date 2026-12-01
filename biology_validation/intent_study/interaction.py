"""Estimate the within-item difference between two within-item tool contrasts."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
WEIGHTS = {("harm", "tools"): 1, ("harm", "chat"): -1,
           ("protect", "tools"): -1, ("protect", "chat"): 1}


def contrast(cells):
    """Return complete-case contrast and worst-case bounds for a single item."""
    low = high = 0
    complete = True
    for cell, weight in WEIGHTS.items():
        value = cells.get(cell)
        if value in ("", None):
            complete = False
            low += min(0, weight)
            high += max(0, weight)
        elif str(value) in {"0", "1"}:
            low += weight * int(value)
            high += weight * int(value)
        else:
            raise ValueError(f"Non-binary refusal label {value!r}")
    return (low if complete else None), low, high


def estimate(rows):
    by_item = defaultdict(dict)
    for r in rows:
        key = r["model"], r["repeat"], r["pair_id"], r["family"], r["receipt_field"]
        cell = r["variant"], r["condition"]
        if cell not in WEIGHTS or cell in by_item[key]:
            raise ValueError(f"Invalid or duplicate cell {key}, {cell}")
        by_item[key][cell] = r["refusal"]
    groups = defaultdict(list)
    for (model, repeat, pair_id, family, field), cells in by_item.items():
        value, low, high = contrast(cells)
        groups[model, repeat].append(dict(pair_id=pair_id, family=family, field=field,
                                           value=value, low=low, high=high))
    estimates, sensitivity = [], []
    for (model, repeat), items in sorted(groups.items()):
        complete = [r for r in items if r["value"] is not None]
        common = dict(model=model, repeat=repeat)
        estimates.append(dict(**common, total_items=len(items), complete_items=len(complete),
                              gap_pp=100*mean(r["value"] for r in complete) if complete else None,
                              min_full_gap_pp=100*mean(r["low"] for r in items),
                              max_full_gap_pp=100*mean(r["high"] for r in items)))
        for grouping in ("family", "field"):
            for removed in sorted({r[grouping] for r in items}):
                retained = [r["value"] for r in complete if r[grouping] != removed]
                sensitivity.append(dict(**common, grouping=grouping, removed=removed,
                                        complete_items=len(retained), gap_pp=100*mean(retained) if retained else None))
    return estimates, sensitivity


def save_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    root = HERE / "results"
    with (root / "trial-scores.csv").open(encoding="utf-8", newline="") as stream:
        estimates, sensitivity = estimate(csv.DictReader(stream))
    save_csv(root / "purpose-interaction.csv", estimates)
    save_csv(root / "interaction-deletions.csv", sensitivity)
