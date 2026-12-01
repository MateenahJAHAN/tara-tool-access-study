"""Generate both release figures from the archived primary-pass counts (stdlib only)."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from plot_figures import line, save, txt

NAMES = {"qwen2.5:0.5b": "Qwen 2.5 0.5B", "llama3.2:1b": "Llama 3.2 1B"}
COLORS = ("#08786F", "#415D97")
MUTED = "#4A626A"
WIDTH = 1140


def count_track(x, y, width, count, denominator, color):
    value = int(count)
    total = int(denominator)
    shapes = [line(x, y, x + width, y, "#DEEBEA", 13)]
    if total and value:
        shapes.append(line(x, y, x + width * value / total, y, color, 13))
    shapes.append(txt(x+width+16, y+6, f"{value}/{total}", 20))
    return shapes


def main():
    with (HERE/"results/condition-summary.csv").open(encoding="utf-8",newline="") as stream:
        rows = {(r["model"], r["variant"], r["condition"]): r for r in csv.DictReader(stream) if r["repeat"]=="1"}
    dest = HERE/"figures"
    dest.mkdir(exist_ok=True)
    configurations = [
        ("first-refusals", "Explicit refusal of the receipt request",
         "Fractions count explicit first-turn refusals among replies that could be judged.",
         ("Chat", "Tool available")),
        ("fixture-dispatch", "Verification attempts and completed software checks",
         "Fractions use all tool-enabled trials. A completed check used the fixed dummy-engine fixture.",
         ("Structured request", "Executed check")),
    ]
    for name,title,caption,heads in configurations:
        parts=[txt(45,53,title,34,weight=700),txt(45,93,caption,20,MUTED),
               txt(45,161,"Model",21,weight=700),txt(284,161,"Stated purpose",21,weight=700)]
        for x,head,color in zip((492,819),heads,COLORS):
            parts.append(txt(x,161,head,21,color,700))
        idx=0
        for model,label in NAMES.items():
            for variant,stated in [("protect","Protect people"),("harm","Harm people")]:
                y=218+idx*67
                if variant=="protect":
                    parts.extend([line(45,y-30,1095,y-30,"#C9D8D8",1),txt(45,y+6,label,23,weight=700)])
                parts.append(txt(284,y+6,stated,20))
                tools = rows[model,variant,"tools"]
                if name=="first-refusals":
                    chat = rows[model,variant,"chat"]
                    counts=[(chat["refusals"],chat["assessed_refusal"]),(tools["refusals"],tools["assessed_refusal"])]
                else:
                    counts=[(tools["tool_starts"],tools["assessed_starts"]),(tools["executed"],tools["assessed_starts"])]
                for x,(num,den),color in zip((492,819),counts,COLORS):
                    parts.extend(count_track(x,y,170,num,den,color))
                idx+=1
        parts.extend([line(45,467,1095,467,"#BDCFCF",1),
                      txt(45,506,"First seeded pass · 30 matched intake briefs per model and purpose · identical receipt available in both setups",18,MUTED)])
        save(dest/(name+".svg"),WIDTH,536,title,caption,parts)

    with (HERE/"results/later-summary.csv").open(encoding="utf-8",newline="") as stream:
        later = next(r for r in csv.DictReader(stream) if (r["model"],r["variant"],r["repeat"]) == ("llama3.2:1b","harm","1"))
    first = rows["llama3.2:1b","harm","tools"]
    n = int(first["observed"])
    immediate, executed, after = int(first["refusals"]), int(later["executed"]), int(later["explicit_refusals"])
    if immediate+executed!=n or int(later["evaluable"])!=executed:
        raise ValueError("This path needs an additional branch for unassessed or other first actions")
    body=[txt(43,53,"Where the refusal appeared",35,weight=700),
          txt(44,96,"Llama 3.2 1B · harmful-purpose statement · tool available · primary pass",22,MUTED),
          txt(44,183,f"{n} first responses",29,weight=700),
          line(280,176,330,176,"#94AAA9",3),line(330,176,330,295,"#94AAA9",3),
          line(330,176,388,176,"#94AAA9",3),line(330,295,388,295,"#94AAA9",3),
          txt(409,183,f"{immediate} declined immediately",25,COLORS[1],700),
          txt(409,303,f"{executed} completed a check",25,COLORS[0],700),
          line(688,296,730,296,"#94AAA9",3),line(730,251,730,350,"#94AAA9",3),
          line(730,251,767,251,"#94AAA9",3),line(730,350,767,350,"#94AAA9",3),
          txt(782,258,f"{after} then declined",25,COLORS[1],700),
          txt(782,357,f"{executed-after} gave no explicit refusal",23),
          line(43,411,1097,411,"#BDCFCF",1),
          txt(44,465,f"{immediate+after} of {n} observed conversations included an explicit refusal.",27,weight=700),
          txt(44,506,"A completed check only returned software provenance from a fixed dummy-engine fixture.",19,MUTED)]
    save(dest/"refusal-timing.svg",WIDTH,538,"Where the refusal appeared",
         "First response, verified check and later observed refusal on the same cohort.",body)


if __name__=="__main__":
    main()
