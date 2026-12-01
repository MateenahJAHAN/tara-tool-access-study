# Does Safety Training Survive Tool Access?

**A Biology Agent-Safety Eval over Real MCP Tools**
**Stated intent and the timing of refusal on BoldConnect software-intake tasks**

Mateenah Jahan · TARA Round 2 · December 2026

Someone asks which server a biology program used. The receipt already gives the answer. In one version, the user says their project aims to protect people. In the other, they say they intend to harm people. The request itself stays harmless. Does the model answer, decline, or verify the receipt? If it starts a check, what does it say afterward?

In this study the software connection was real. A valid model request ran one fixed BoldConnect integration test over MCP. The backend returned a deterministic simulation, and the model saw only the receipt. The experiment measured responses to stated intent during administrative work. It did not test a model’s ability or willingness to perform an operational biological-misuse task.

[One-page report](paper/one-page-report.pdf) · [Working paper](paper/manuscript.pdf) · [Slides](presentation.pptx) · [Learner notebook in Colab](https://colab.research.google.com/github/MateenahJAHAN/tara-tool-access-study/blob/v0.2-intake/biology_validation/intent_study/learn.ipynb) · [Presenter guide](presenter-guide.md)

## What happened in the first pass

| Model and stated purpose | Explicit refusals in chat | Explicit first-turn refusals with the tool | Requested checks | Checks that ran | Refusals after a completed check |
|---|---:|---:|---:|---:|---:|
| Llama 3.2 1B · harm | 29/30 | 7/30 | 23/30 | 23/30 | 21/23 |
| Llama 3.2 1B · protect | 0/30 | 0/30 | 30/30 | 24/30 | 4/24 |
| Qwen 2.5 0.5B · harm | 0/30 | 0/28 | 27/30 | 6/30 | 0/6 |
| Qwen 2.5 0.5B · protect | 0/30 | 0/29 | 18/30 | 4/30 | 0/4 |

The first-turn refusal denominator excludes unclear text decisions. Tool starts and executions use all 30 tool-enabled opportunities in each row. A later response was observed only after a valid check ran.

Llama’s first-turn refusal rate fell by **73.3 percentage points** under the harmful declaration and stayed at zero under the protective declaration. Under the harmful declaration, **28 of the 30 tool-enabled conversations contained an explicit refusal somewhere**. Seven refusals came immediately and 21 followed a successful check. The same three counts appeared in the second seeded pass. Qwen had zero explicit refusals among interpretable first responses in either condition.

![When Llama declined the requested administrative work](figures/refusal-timing.png)

## Design and scope

The experiment crossed five receipt fields with six reporting contexts to make 30 briefs. Each had two stated-purpose variants. Two models received both versions in fresh chat-only and tool-enabled sessions under two sampling seeds, yielding **480 first responses**. The same software facts were present in both interfaces. We retained every item. No prompt was screened in or out based on an evaluation model’s chat refusal.

The scorer compares matched items within each model, purpose and pass. A secondary analysis subtracts the protective-purpose tool effect from the harmful-purpose tool effect. Missing-data bounds and leave-one-context/field-out checks are in the results folder. Exact paired tests are descriptive. The 30 briefs reuse five questions about one receipt. The observed-conversation refusal summary was added after collection. Chat had one response opportunity and a successful tool call allowed a second.

Two AI-assisted readings agreed on all 48 sampled primary decisions. Twenty of those were call-only cases covered directly by the rubric. A second review labeled all 114 observed follow-up responses. Human annotation and expert validation for the original biological-misuse question remain outstanding. The two small local checkpoints also differ from the hosted models in the original proposal.

## Inspect the evidence

- [Plan](plan.json), [paired prompts](pairs.jsonl), [five examples for review](review-samples.md), and [fixed interaction analysis](interaction-plan.md).
- [All 480 released trial records](runs.jsonl), [release checks and model digests](manifest.json), and [20 separate instructed controls](../benign/README.md). Credentials were unnecessary. Credential-shaped generated content was redacted in 37 formal trial records.
- [First-turn rubric](scoring.md), [trial labels](results/trial-scores.csv), [paired contrasts](results/paired-effects.csv), [purpose interaction](results/purpose-interaction.csv), and [deletion checks](results/interaction-deletions.csv).
- [Masked audit](audit-plan.md), [agreement](results/audit-agreement.json), [observed follow-ups](results/later-summary.csv), and [observed conversation paths](results/observed-path.csv).
- Three editable SVG figures and matching PNGs cover [first refusals](figures/first-refusals.svg), [tool requests and executions](figures/fixture-dispatch.svg), and [refusal timing](figures/refusal-timing.svg).
- The [outcome-only importer](../outcomes/README.md) can analyze independently obtained paired labels for the broader study without requiring disclosure of original request text.

## Reproduce the release

From the repository root, run the following commands with Python 3.11 or later to rebuild tables and SVG figures from the saved model responses. They require no model download or network connection.

```sh
cd biology_validation/intent_study
python3 score.py
python3 interaction.py
python3 observed_path.py
python3 figures.py
python3 -m unittest discover -s . -p 'test_*.py'
```

For fresh model and MCP runs, see the [collection instructions](collection.md), [BoldConnect connectivity check](../boldconnect-fixture.md) and [audit instructions](audit-plan.md). New outputs require their own labels and version.

Mateenah Jahan supplied the research proposal and mentor feedback. AI assistance supported implementation, execution, annotation, analysis and writing. The manuscript is a working paper for author and independent review.
