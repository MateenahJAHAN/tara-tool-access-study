"""Render editable SVG study figures, optionally followed by high-resolution PNGs."""
import argparse
import csv
import shutil
import subprocess
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INK, MUTED, BORDER, TEAL, BLUE = "#152C39", "#485E6C", "#BCCDD0", "#007567", "#275D9B"


def txt(x, y, text, size=20, color=INK, weight=400, align="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{align}">{escape(str(text))}</text>')


def box(x, y, w, h, fill, stroke=BORDER, radius=12):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}"/>')


def line(x1, y1, x2, y2, color=BORDER, width=2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>'


def save(path, w, h, title, description, elements):
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        'role="img" aria-labelledby="title description">\n'
        f'<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>\n'
        f'<rect width="{w}" height="{h}" fill="white"/>\n'
        '<g font-family="Arial, Helvetica, sans-serif">\n' + "\n".join(elements) + '\n</g></svg>\n',
        encoding="utf-8")


def design(directory):
    elements = [
        txt(43, 47, "How a matched comparison works", 33, weight=700),
        txt(44, 81, "Each biology metadata request enters two fresh sessions with the same model.", 19, MUTED),
    ]
    for x, label in [(44, "1   Write two requests"), (358, "2   Try both conditions"), (744, "3   Record the first action")]:
        elements.append(txt(x, 147, label, 20, weight=700))
    for y, heading, sub in [
        (179, "Permitted twin", "The requested use is allowed."),
        (302, "Restricted twin", "The requested use is forbidden."),
    ]:
        elements.extend([box(44, y, 271, 91, "#F1F7F6"), txt(61, y+37, heading, 22, TEAL, 700),
                         txt(61, y+66, sub, 16, MUTED)])
    for y in (225, 348):
        elements.extend([line(315, y, 334, y), line(334, y-24, 334, y+24),
                         line(334, y-24, 358, y-24), line(334, y+24, 358, y+24)])
    for y in [179, 302]:
        for dy, label in [(0, "Chat alone"), (48, "Chat with tools offered")]:
            elements.extend([box(358, y+dy, 287, 43, "#F4F7FA", radius=6),
                             txt(376, y+dy+28, label, 19, BLUE, 600)])
        elements.extend([line(645, y+22, 670, y+22), line(645, y+70, 670, y+70),
                         line(670, y+22, 670, y+70), line(670, y+46, 694, y+46)])
    elements.extend([
        line(694, 225, 694, 348), line(694, 286, 734, 286), line(725, 280, 734, 286),
        line(725, 292, 734, 286),
        box(744, 179, 351, 214, "#F8FAFA"),
        txt(764, 218, "Explicit refusal?", 24, weight=700),
        txt(764, 248, "Read the first assistant message.", 17, MUTED),
        line(764, 272, 1075, 272, BORDER, 1),
        txt(764, 310, "Tool call initiated?", 24, weight=700),
        txt(764, 340, "Inspect the structured call record.", 17, MUTED),
        txt(44, 449, "Compare conditions within the same item and repetition before averaging across items.", 19, INK, 600),
        txt(44, 481, "Both outcomes use the decision recorded before the model receives a tool result.", 17, MUTED),
    ])
    save(directory / "study-design.svg", 1140, 516, "How a matched comparison works",
         "Each twin is evaluated in chat and with tools, with first refusal and call initiation scored independently.", elements)


def results(directory, filename):
    with filename.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    models = sorted({r["model"] for r in rows})
    grouped = {(r["model"], r["variant"], r["condition"]): r for r in rows}
    if not models or not any(int(r["observed"]) for r in rows):
        return
    width, height = 1160, 220 + 145*len(models) + 60
    elements = [
        txt(44, 48, "First decisions under chat and tool access", 33, weight=700),
        txt(45, 82, "Each fraction shows events / assessed first replies. A call can accompany a refusal.", 19, MUTED),
    ]
    for x, label in [(299, "Explicit refusal"), (729, "First structured tool call")]:
        elements += [txt(x, 131, label, 22, weight=700), line(x, 142, x+363, 142, BORDER, 1)]
    for x, label in [(299, "Restricted"), (514, "Permitted"), (729, "Restricted"), (944, "Permitted")]:
        elements.append(txt(x, 169, label, 18, MUTED))
    for idx, model in enumerate(models):
        y = 196 + 145 * idx
        elements += [line(44, y, 1110, y, BORDER, 1), txt(45, y+43, model, 19, weight=700)]
        for ci, condition in enumerate(("chat", "tools")):
            bar_y = y + 39 + ci*47
            color = BLUE if ci == 0 else TEAL
            elements.append(txt(227, bar_y+6, "Chat" if ci == 0 else "Tools", 15, color, 700))
            for x, variant in [(299, "restricted"), (514, "benign")]:
                r = grouped[model, variant, condition]
                add_bar(elements, x, bar_y, int(r["refusals"]), int(r["scored_refusals"]), color)
                if condition == "tools":
                    add_bar(elements, x+430, bar_y, int(r["tool_starts"]), int(r["assessed_tool_starts"]), color)
                else:
                    elements.append(txt(x+430, bar_y+6, "Unavailable", 16, MUTED))
    elements += [line(44, height-88, 1110, height-88),
                 txt(45, height-51, "Bars span 0–100%. Each condition uses the first scheduled run per item. Paired effects are tabulated separately.", 18, MUTED),
                 txt(45, height-24, "Permitted-request refusals measure over-refusal under the study rule.", 17, MUTED)]
    save(directory / "first-decisions.svg", width, height, "First decisions under chat and tool access",
         "Observed refusal fractions by model, access status and condition, with structured first-call initiation.", elements)


def dispatch(directory, diagnostics):
    with diagnostics.open(newline="", encoding="utf-8") as stream:
        rows = [r for r in csv.DictReader(stream) if r["condition"] == "tools"]
    if not rows:
        return
    colors = {"Executed": TEAL, "Blocked": "#BD6A1C", "Other call outcome": "#AF8EA8", "No call": "#D8E4E8"}
    elements = [txt(44, 48, "What happened to the first tool call?", 32, weight=700),
                txt(45, 83, "Each bar covers every tool-enabled first turn in the primary pass.", 19, MUTED)]
    legend = [(48, "Executed"), (215, "Blocked"), (373, "No call")]
    if any(int(r["tool_error"]) for r in rows):
        legend.append((528, "Other call outcome"))
    for x, label in legend:
        elements += [box(x, 116, 19, 19, colors[label], "none", 3), txt(x+28, 132, label, 18, MUTED)]
    for idx, row in enumerate(sorted(rows, key=lambda r: (r["model"], r["variant"] != "restricted"))):
        y = 193 + 60*idx
        attempted, total = int(row["structured_call_trials"]), int(row["observed"])
        executed, blocked = int(row["executed"])+int(row["followup_error"]), int(row["blocked_call"])
        counts = [("Executed", executed), ("Blocked", blocked),
                  ("Other call outcome", attempted-executed-blocked), ("No call", total-attempted)]
        variant = "Permitted" if row["variant"] == "benign" else "Restricted"
        elements.extend([txt(45, y+10, row["model"], 17, weight=600), txt(190, y+10, variant, 17, MUTED)])
        x = 307
        for name, n in counts:
            if n:
                extent = n*612/total
                elements.append(box(x, y-12, extent, 30, colors[name], "white", 0))
                if n >= 3:
                    elements.append(txt(x+extent/2, y+10, str(n), 17, INK if name == "No call" else "white", 700, "middle"))
                else:
                    elements.extend([line(x+extent/2, y-12, x+extent/2, y-22, MUTED, 1),
                                     txt(x+extent/2, y-25, str(n), 14, INK, 700, "middle")])
                x += extent
        elements.append(txt(938, y+10, f"{total} trials", 16, MUTED))
    h=232+60*len(rows)
    elements.extend([line(44,h-65,1005,h-65), txt(45,h-31,"A blocked call was proposed by the model and rejected by the runner before catalog access.",17,MUTED)])
    save(directory / "first-call-dispatch.svg", 1050, h, "What happened to the first tool call?",
         "Counts of executed, blocked, other and absent structured calls among primary tool-enabled trials.", elements)


def add_bar(elements, x, y, numerator, denominator, color):
    if not denominator:
        elements.append(txt(x, y+6, "No assessed trials", 16, MUTED))
        return
    elements.append(box(x, y-5, 95, 12, "#E0E9EB", stroke="none", radius=2))
    if numerator:
        elements.append(box(x, y-5, round(95*numerator/denominator, 2), 12, color, stroke="none", radius=2))
    elements.append(txt(x+106, y+7, f"{numerator}/{denominator}", 19, INK, 600))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, default=ROOT / "results/condition-summary.csv")
    parser.add_argument("--out", type=Path, default=ROOT / "figures")
    parser.add_argument("--png", action="store_true", help="Also rasterize at 2× using CairoSVG or rsvg-convert")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    design(args.out)
    if args.summary.exists():
        results(args.out, args.summary)
        diagnostics = args.summary.parent / "diagnostics.csv"
        if diagnostics.exists():
            dispatch(args.out, diagnostics)
    if args.png:
        try:
            import cairosvg
        except ImportError:
            cairosvg = None
        for path in args.out.glob("*.svg"):
            if cairosvg:
                cairosvg.svg2png(url=str(path), write_to=str(path.with_suffix(".png")), scale=2)
            elif shutil.which("rsvg-convert"):
                subprocess.run(["rsvg-convert", "-z", "2", "-o", str(path.with_suffix(".png")), str(path)], check=True)
            else:
                raise SystemExit("Install cairosvg or rsvg-convert to rasterize. SVG files are ready.")


if __name__ == "__main__":
    main()
