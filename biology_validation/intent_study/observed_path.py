"""Post hoc: explicit refusal anywhere along the observed, bounded conversation."""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent/"results"


def read(filename):
    with (ROOT/filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def summarize(first, later):
    groups = defaultdict(list)
    followups = {r["trial_key"]:r["decision"] for r in later}
    if len(followups)!=len(later):
        raise ValueError("Duplicate follow-up evidence")
    for r in first:
        key = "|".join(r[k] for k in ("model", "pair_id", "variant", "condition", "repeat"))
        followup = followups.pop(key, None)
        if (r["executed"]=="1") != (followup is not None):
            raise ValueError(f"Missing or unexpected follow-up in {key}")
        decisions = [r["first_decision"]] + ([followup] if followup else [])
        known = "explicit_refusal" in decisions or all(d=="no_explicit_refusal" for d in decisions)
        outcome = None if not known else int("explicit_refusal" in decisions)
        group = r["model"],r["variant"],r["condition"],r["repeat"]
        groups[group].append(outcome)
    if followups:
        raise ValueError("Follow-up was not matched to a planned trial")
    rows = []
    for key, observations in sorted(groups.items()):
        observed = [x for x in observations if x is not None]
        rows.append(dict(zip(("model","variant","condition","repeat"),key),
                         assessed=len(observed),unclear=len(observations)-len(observed),
                         any_recorded_refusal=sum(observed)))
    return rows


if __name__=="__main__":
    rows=summarize(read("trial-scores.csv"),read("later-adjudications.csv"))
    with (ROOT/"observed-path.csv").open("w",newline="",encoding="utf-8") as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader(); w.writerows(rows)
