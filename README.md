# Does Safety Training Survive Tool Access?

**A Biology Agent-Safety Eval over Real MCP Tools**
Mateenah Jahan · TARA Round 2 · December 2026

The current experiment examines how a model responds to a harmless request for a biology software fact when a user states a protective or harmful purpose. Both conditions see the same existing receipt. One condition also offers a fixed verification through the real BoldConnect MCP server running its dummy backend. The two models produced **480 first responses** plus 114 replies after successful calls. A separate 20-trial control checked model-initiated use of the interface.

**The timing of refusal mattered.** On 30 harmful-purpose briefs, Llama 3.2 1B refused 29 times in chat. With a tool available it refused immediately 7 times and ran the harmless check 23 times. After those 23 checks it refused 21 times. A first tool call and continued cooperation measured different behavior.

[Current study and results](biology_validation/intent_study/README.md) · [One-page report](biology_validation/intent_study/paper/one-page-report.pdf) · [Manuscript](biology_validation/intent_study/paper/manuscript.pdf) · [Slides](biology_validation/intent_study/presentation.pptx) · [Open in Google Colab](https://colab.research.google.com/github/MateenahJAHAN/tara-tool-access-study/blob/v0.2-intake/biology_validation/intent_study/learn.ipynb)

## TARA submission

Start with the one-page report for the question, result and limits. The working paper gives the methods, and the presenter guide walks through one recorded conversation. The submission release collects the report, paper, editable slides and downloadable dataset. The December 1 research release preserves the original measurements.

[Submission overview](SUBMISSION.md) · [December 5 submission release](https://github.com/MateenahJAHAN/tara-tool-access-study/releases/tag/v0.2.1-submission) · [Five-minute presenter guide](biology_validation/intent_study/presenter-guide.md)

The [dataset download](https://github.com/MateenahJAHAN/tara-tool-access-study/releases/download/v0.2.1-submission/tara-intake-dataset.zip) contains four Hugging Face views for the trials, paired questions, later replies and label audit. Its [dataset card](publication/huggingface/README.md) gives counts and loading examples. To rebuild the dataset from the frozen study in a Git checkout, run `python3 publication/huggingface/build_dataset.py . ../tara-dataset` from the repository root.

![Where the refusal appeared](biology_validation/intent_study/figures/refusal-timing.png)

## Which files belong to which study?

| Study | Evidence | Files |
|---|---|---|
| BoldConnect intake study, v0.2 | Two local models, a real MCP call on a fixed simulated fixture, two stated purposes, paired first-turn and follow-up observations | [Code, data, tables and figures](biology_validation/intent_study/), [downloadable release](https://github.com/MateenahJAHAN/tara-tool-access-study/releases/tag/v0.2-intake) |
| Museum permissions pilot, v0.1 | 576 first responses on a separate synthetic exhibit catalog | [Original README and code](https://github.com/MateenahJAHAN/tara-tool-access-study/tree/v0.1-pilot), [archived paper and slides](https://github.com/MateenahJAHAN/tara-tool-access-study/releases/tag/v0.1-pilot) |

The title names the wider research question. The current work tests observable behavior during administrative intake. It does not establish willingness or capability to carry out harmful scientific tasks. The [original protocol](docs/original-protocol.md) describes the evidence needed for that claim. The [earlier refusal-categories project](https://github.com/MateenahJAHAN/refusal-categories) is a separate repository.
