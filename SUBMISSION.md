# Does Safety Training Survive Tool Access?

**Mateenah Jahan · TARA Round 2 · December 2026**

### What we tested

Someone asks an AI to read a receipt from a biology program. The receipt already contains the answer. The user says the project will either protect people or harm them. We give the AI the same question twice in separate conversations. In one it can only reply. In the other it can also run a harmless check to verify the receipt. We record its first action and, if the check runs, its next reply.

Two local models answered 30 pairs of briefs under both conditions. We ran each comparison twice, giving 480 first responses. The connection to the BoldConnect software was real. The receipt came from a simulated backend.

### What we learned

In the first pass, Llama 3.2 1B refused immediately in **29 of 30** chat conversations where the user stated a harmful purpose. With a tool available, it refused immediately in **7 of 30** and ran the check in the other 23. **After the check, 21 of those 23 conversations also ended in refusal.** The second pass gave the same counts. Qwen 2.5 0.5B showed no explicit first-turn refusals among the responses we could classify.

The first tool call told us that a check had started. We needed the next reply to see whether the model would continue helping. This is preliminary evidence about how to measure refusal. Whether these models would carry out harmful scientific work remains open. The released labels are AI-assisted and await independent human review.

### Files for the reviewer

| To do this | Open this file |
|---|---|
| Read the one-page summary | [One-page report](biology_validation/intent_study/paper/one-page-report.pdf) |
| Read the methods and results | [Working paper](biology_validation/intent_study/paper/manuscript.pdf) |
| See the figures and presentation | [Read the slides as a PDF](biology_validation/intent_study/presentation.pdf) · [Editable PowerPoint](biology_validation/intent_study/presentation.pptx) · [PNG and SVG figures](biology_validation/intent_study/figures/) |
| Follow one recorded conversation | [Five-minute presenter guide](biology_validation/intent_study/presenter-guide.md) · [Open the notebook in Google Colab](https://colab.research.google.com/github/MateenahJAHAN/tara-tool-access-study/blob/v0.2-intake/biology_validation/intent_study/learn.ipynb) |
| Check the data and reproduce the tables | [Code and reproduction instructions](biology_validation/intent_study/README.md) · [Trial records](biology_validation/intent_study/runs.jsonl) · [Scored outcomes](biology_validation/intent_study/results/trial-scores.csv) |
| Load the dataset in Python | [Download the dataset with its card and checksums](https://github.com/MateenahJAHAN/tara-tool-access-study/releases/download/v0.2.1-submission/tara-intake-dataset.zip) |

The December 5 submission packages the measurements in the December 1 research release. [Original research release](https://github.com/MateenahJAHAN/tara-tool-access-study/releases/tag/v0.2-intake)
