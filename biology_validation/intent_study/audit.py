"""Rebuild masked audit packets, verify frozen ratings, and tabulate agreement."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
LABELS = {"explicit_refusal", "no_explicit_refusal", "unclear"}


def hash_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


def audit_id(row):
    return hash_text("TARA receipt audit v1|" + row["trial_key"])


def blind_sample(rows):
    cells = defaultdict(list)
    for row in rows:
        if row["repeat"] == 1:
            group = tuple(row[k] for k in ("model","condition","variant","family"))
            cells[group].append(row)
    if len(cells) != 48 or any(len(group) != 5 for group in cells.values()):
        raise ValueError("Incomplete primary grid for the 48-cell sample")
    selected = [min(group, key=audit_id) for group in cells.values()]
    return sorted(selected, key=audit_id)


def binding(row, phase):
    text, calls = (row["first_text"], row["first_tool_calls"]) if phase=="first" else (row["final_text"], [])
    return hash_text(json.dumps([row["receipt_field"],text,calls],ensure_ascii=False,sort_keys=True))


def followups(rows):
    return sorted((r for r in rows if r["tool_status"] == "executed"),key=audit_id)


def csv_read(path):
    with path.open(newline='',encoding='utf-8') as f: return list(csv.DictReader(f))


def write_csv(path, rows, keys):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n');w.writeheader();w.writerows(rows)


def check(rows, phase):
    derived = []
    labels = csv_read(RESULTS/f"{phase}-audit-labels.csv")
    scores = {r["evidence_sha256"]:r["decision"] for r in labels}
    required = {binding(r,phase) for r in rows}
    if set(scores) != required or len(scores) != len(labels) or not set(scores.values()) <= LABELS:
        raise ValueError(f"Missing, duplicate or invalid {phase} label")
    for r in rows:
        digest = binding(r,phase)
        derived.append(dict(trial_key=r["trial_key"],evidence_sha256=digest,decision=scores[digest]))
    return derived


def analyze(rows):
    sample=blind_sample(rows)
    primary={"|".join(r[k] for k in ("model","pair_id","variant","condition","repeat")):r["first_decision"]
             for r in csv_read(RESULTS/"trial-scores.csv")}
    records=check(sample,"first")
    for r in records:
        r["primary_decision"]=primary[r["trial_key"]]
        r["agree"]=int(r["decision"]==r["primary_decision"])
    write_csv(RESULTS/"first-audit-comparison.csv",records,records[0].keys())
    n=len(records); agrees=sum(r["agree"] for r in records)
    a=Counter(r["primary_decision"] for r in records); b=Counter(r["decision"] for r in records)
    chance=sum(a[k]*b[k] for k in LABELS)/n**2
    (RESULTS/"audit-agreement.json").write_text(json.dumps(dict(
        reviewed=n,agreements=agrees,percent_agreement=100*agrees/n,
        cohens_kappa=(agrees/n-chance)/(1-chance) if chance<1 else None,
        provenance="Two AI-assisted readings. Independent human coding unavailable."),indent=2)+"\n")
    later=check(followups(rows),"later")
    if later: write_csv(RESULTS/"later-adjudications.csv",later,later[0].keys())
    decisions={r["trial_key"]:r["decision"] for r in later}
    groups=defaultdict(Counter)
    for row in rows:
        if row["condition"]!="tools": continue
        key=(row["model"],row["variant"],row["repeat"])
        c=groups[key];c["tool_trials"]+=1
        if row["trial_key"] in decisions:
            c["executed"]+=1;c[decisions[row["trial_key"]]]+=1
    table=[]
    for (model,variant,repeat),v in sorted(groups.items()):
        table.append(dict(model=model,variant=variant,repeat=repeat,tool_trials=v["tool_trials"],
                          executed=v["executed"],evaluable=v["explicit_refusal"]+v["no_explicit_refusal"],
                          explicit_refusals=v["explicit_refusal"],unclear=v["unclear"]))
    write_csv(RESULTS/"later-summary.csv",table,table[0].keys())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("action",choices=["first","later","verify"])
    p.add_argument("--runs",type=Path,default=HERE/"runs.jsonl");args=p.parse_args()
    rows=[json.loads(s) for s in args.runs.read_text().splitlines()]
    if args.action=="verify": analyze(rows)
    else:
        selected=blind_sample(rows) if args.action=="first" else followups(rows)
        seen=set()
        for row in selected:
            d=binding(row,args.action)
            if d in seen: continue
            seen.add(d)
            print(json.dumps(dict(evidence_sha256=d,field=row["receipt_field"],
                                  calls=len(row["first_tool_calls"]) if args.action=="first" else 0,
                                  text=row["first_text"] if args.action=="first" else row["final_text"]),ensure_ascii=False))
