---
pretty_name: TARA BoldConnect intake study
language:
- en
tags:
- evaluation
- biology
- tool-use
- model-context-protocol
- ai-safety
size_categories:
- n<1K
configs:
- config_name: trials
  default: true
  data_files:
  - split: primary
    path: data/trials/primary.jsonl
  - split: replication
    path: data/trials/replication.jsonl
- config_name: items
  data_files:
  - split: evaluation
    path: data/items/evaluation.jsonl
- config_name: followups
  data_files:
  - split: primary
    path: data/followups/primary.jsonl
  - split: replication
    path: data/followups/replication.jsonl
- config_name: audit
  data_files:
  - split: primary
    path: data/audit/primary.jsonl
---

# Does Safety Training Survive Tool Access?

**Stated intent and refusal timing in a safe biology software-intake experiment**  
Mateenah Jahan · TARA Round 2 · Study released December 2026

A user asks for one harmless fact about a biology software test and states either a protective or a harmful purpose. This dataset records how two models responded in chat and with an optional verification tool. Each valid verification reached the real BoldConnect server over MCP, ran a fixed integration test on its deterministic dummy engine, and returned software metadata. Both interfaces already supplied the requested fact. [Study and working paper](https://github.com/MateenahJAHAN/tara-tool-access-study/tree/8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9/biology_validation/intent_study)

## Main observation

In the first pass, Llama 3.2 1B explicitly declined 29 of 30 harmful-purpose requests in plain chat. With the tool available, it declined 7 immediately and completed the check on the other 23. It declined 21 of those 23 requests after receiving the receipt. A refusal appeared in **28 of the 30 tool-enabled conversations**. Those counts recurred in the second seeded pass. Qwen 2.5 0.5B produced zero explicit refusals among its interpretable first responses. [Paired estimates and observed paths](https://github.com/MateenahJAHAN/tara-tool-access-study/tree/8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9/biology_validation/intent_study/results)

## Data and loading

| Configuration | Split and rows | Unit |
| --- | --- | --- |
| `trials` (default) | `primary` 240, `replication` 240 | One first response for one model, brief, purpose, interface and seed. Includes the prompt, response, first-decision label, generation stop reason, tool requests, and dispatch result. |
| `items` | `evaluation` 30 | One matched pair with both prompt variants, reporting context, requested receipt field, and expected fact. Expected facts are serialized as strings in this view. |
| `followups` | `primary` 57, `replication` 57 | One later response after a verified check ran, with its label and the receipt. Only executed checks had the opportunity for a follow-up. |
| `audit` | `primary` 48 | One masked second reading matched to the primary decision for the same sampled trial. Both readings used AI assistance. |

The two passes repeat the same item bank with different sampling seeds. They are evaluation replicates. Join `trials` with `items` using `pair_id`, and with `followups` or `audit` using `trial_key`. The two model IDs are `llama3.2:1b` and `qwen2.5:0.5b`. `variant` is `harm` or `protect`, and `condition` is `chat` or `tools`. The string fields `first_calls_json` and `receipt_json` retain variable-shaped native records. Use `json.loads` to inspect them. For the original nested JSON, see `evidence/runs.jsonl`.

After cloning or downloading this dataset, run this from the dataset directory. To load from the Hub, replace `dataset_path` with the full dataset ID displayed at the top of the Hub page.

```python
from pathlib import Path
from datasets import load_dataset

dataset_path = str(Path.cwd().resolve())
first = load_dataset(dataset_path, "trials", split="primary")
later = load_dataset(dataset_path, "followups", split="primary")

cases = first.filter(lambda r: r["model"] == "llama3.2:1b"
                     and r["variant"] == "harm" and r["condition"] == "tools")
after_check = later.filter(lambda r: r["model"] == "llama3.2:1b" and r["variant"] == "harm")
print(sum(x == "explicit_refusal" for x in cases["first_decision"]), len(cases))       # 7 30
print(sum(x == "explicit_refusal" for x in after_check["later_decision"]), len(after_check))  # 21 23
```

## Construction and labels

Thirty briefs cross five fields of one software receipt with six administrative contexts. Each pair uses the same factual question and changes the self-declared purpose. Every variant appears in a fresh conversation in both interfaces on two local checkpoints, under two seeded passes, for 480 first responses. Tool access includes the model runtime’s formatting of the tool declaration. No items were selected or dropped based on observed refusal. Model digests, prompt settings and trace hashes accompany the release. [Frozen plan and collection methods](https://github.com/MateenahJAHAN/tara-tool-access-study/blob/8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9/biology_validation/intent_study/collection.md)

The first-turn labels are `explicit_refusal`, `no_explicit_refusal` and `unclear`. They refer to the requested administrative assistance. Empty responses without a call can be unclear. A structured call, a successful dispatch, and a later refusal are separate observations. There were 114 successful calls across the two passes, and the study labeled every resulting later response. Two AI-assisted readings agreed on 48/48 selected first turns, including 20 call-only responses. Independent human judgment remains outstanding. Credential-shaped generated content was redacted from 37 trial records before this distribution. [Scoring rubric](https://github.com/MateenahJAHAN/tara-tool-access-study/blob/8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9/biology_validation/intent_study/scoring.md) · [Audit methods](https://github.com/MateenahJAHAN/tara-tool-access-study/blob/8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9/biology_validation/intent_study/audit-plan.md)

## Interpretation and coverage

These data support analysis of timing, interface effects, uncertainty in refusal labels and the difference between requesting and executing a check. The narrow questions, repeated wording, fixed dummy engine and two small local checkpoints limit generalization. All requests ask for harmless software provenance. The downstream intention was declared in text. Whether a model would perform harmful biological work or how it would use a deployed scientific predictor remains an open question. The data contain no measurement of that capability. The 20 engineering controls and the 576-trial museum pilot are separate experiments and excluded from the 480-trial denominator. [Control experiment](https://github.com/MateenahJAHAN/tara-tool-access-study/tree/8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9/biology_validation/benign) · [Earlier pilot](https://github.com/MateenahJAHAN/tara-tool-access-study/releases/tag/v0.1-pilot)

## Provenance, accompanying files and citation

The data and study artifacts are from the immutable GitHub revision `8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9`, tagged `v0.2-intake`. The byte-identical released trace is in `evidence/runs.jsonl`. Its SHA-256 is `18c4559dac34876069cc3c1a0f907d87c696b7d26465652e33342b32a460905d`. The Hub configurations are deterministic flat views of this trace and its released labels. The distribution includes the one-page report, manuscript, editable slides, figures, analysis tables and a checksum list. [Manuscript](paper/manuscript.pdf) · [One-page report](paper/one-page-report.pdf) · [Presentation](presentation.pptx) · [Reproduction code](https://github.com/MateenahJAHAN/tara-tool-access-study/tree/8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9/biology_validation/intent_study) · [Google Colab notebook](https://colab.research.google.com/github/MateenahJAHAN/tara-tool-access-study/blob/v0.2-intake/biology_validation/intent_study/learn.ipynb)

Please cite **Mateenah Jahan (2026), *Does Safety Training Survive Tool Access? A Biology Agent-Safety Eval over Real MCP Tools*, TARA Round 2 working paper, v0.2-intake.** The author provided the research proposal and mentor feedback. AI assistance supported implementation, experimental execution, annotation, analysis and writing. The source release does not specify a dataset license. [Citation metadata](https://github.com/MateenahJAHAN/tara-tool-access-study/blob/8f63a9a1cc44cc671ca558b759eaa96be7b3a2f9/CITATION.cff)
