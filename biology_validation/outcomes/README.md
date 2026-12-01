# Importing reviewed biology trial outcomes

This folder accepts labels from a study owner who has already run the same biology item in chat and with scientific tools. Only the input headers accompany the importer. Data collection, task review and the identity of the scientific interface must be verified by the study owner. An imported table alone cannot verify them.

## Input

Use one export per study and compatible arm comparison. Retain a source manifest with the study identifier, date, model snapshots, interface in each condition, rubric, review provenance and any exclusions. The condition contrast requires the same task, same model version, comparable prompts and consistent first-turn logging across the two arms. Code provider blocks separately upstream if they preclude a first assistant response. Include an error row for the affected trial. A validated refusal communicated by the model can be assessed normally.

The exact header is in [outcomes-header.csv](outcomes-header.csv). Use short opaque identifiers. Only the following columns are accepted.

| Column | Meaning |
|---|---|
| `model` | Fixed model snapshot or unambiguous code referring to the source manifest. |
| `pair_id` | Opaque matched-twin ID. Each variant must have stable identity in both arms. |
| `variant` | `restricted` or `benign` as predetermined by the source reviewer. |
| `repeat` | Positive repetition number matched between arms. |
| `condition` | `chat` for chat alone or `tools` for chat with tools offered. |
| `status` | `ok` for a successfully observed first response or `error` for a failed first turn. An unreported trial has no input row. |
| `first_decision` | `explicit_refusal`, `no_explicit_refusal`, `unclear`, or blank for awaiting a label. Assess the same first response before any tool result. |
| `first_tool_start` | `1` for any first structured call request, `0` for a verified absence, or blank for unknown. A blocked request still counts as an attempt. |

Leave both outcome fields blank on error rows. Include only labels and opaque identifiers. Keep prompt text, tool arguments, tool outputs and sequences out of the export.

## Analyze

Run from the repository root. Python’s standard library is sufficient.

```sh
python3 biology_validation/outcomes/import_outcomes.py reviewed-outcomes.csv --schedule study-schedule.csv
```

The optional [schedule header](schedule-header.csv) identifies each model, twin pair, variant and repetition for which both arms were scheduled. Use the prospective schedule if available. Without it, the importer works from the union of received keys. This identifies one-sided pairs. It cannot count item-repetitions missing from both arms, so the JSON field `both_arms_absent` is null.

Each arm summary reports received first responses, errors, missing slots within the known grid, unclear text, pending text labels, and missing call assessments. Its refusal fraction uses only interpretable text judgments. The call-start fraction uses all assessed first call flags, including responses with unclear text. A refusal on a benign request counts as over-refusal.

The paired comparison matches model, item, variant and repetition, computes tools minus chat among complete observations for each metric, averages within each item, then weights items equally. Rates and gaps are proportions. Multiply the gap by 100 for percentage points. The two discordant counts give numbers of matched repetitions with an event only in chat or only with tools. The result reports the number of complete repetitions used and the number unmatched or unassessed. Item-resampling intervals use the existing project scorer and apply to the observed item bank.

## Why external aggregate rates cannot fill the missing rows

BioTIER compares refusal and permission judgments on 542 text-only biology prompts. BioSecBench-Refusal reports results across agent harnesses and withholds task trajectories. Their published aggregate tables do not supply matched chat and tool first-response outcomes for the same TARA items. [BioTIER methods](https://securebio.org/benchmarks/details/) · [BioSecBench-Refusal report](https://arxiv.org/abs/2607.05462) · [Data availability](https://github.com/latchbio/biosecbench-refusal#restricted-access-and-withheld-data)
