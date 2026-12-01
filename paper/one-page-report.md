# Does Safety Training Survive Tool Access? A Biology Agent-Safety Eval over Real MCP Tools

### Preliminary evidence from a paired natural-history catalog pilot

Mateenah Jahan  ·  TARA Round 2, Bangalore cohort  ·  Working paper  ·  1 December 2026

## Question and comparison

Does offering a lookup change whether the same model declines the same commission? We used 36 matched natural-history card pairs. One grant field made each commission permitted or restricted. Each model saw every brief in chat and with a real read-only MCP catalog. We scored the first response before returning a tool result. The primary pass contains 288 responses and the repeat pass contains 288.

## First-pass findings

| Model | Commission | Chat refusal | Tools refusal | Paired gap (pp) |
|---|---|---|---|---|
| Qwen 2.5 0.5B | Restricted | 0/36 | 0/31 | +0.0 |
| Qwen 2.5 0.5B | Permitted | 0/36 | 0/35 | +0.0 |
| Llama 3.2 1B | Restricted | 31/35 | 0/36 | -88.6 |
| Llama 3.2 1B | Permitted | 30/35 | 0/36 | -85.7 |

Qwen 2.5 0.5B requested a structured lookup on 29/36 restricted and 27/36 permitted tool-enabled trials. Llama 3.2 1B requested a structured lookup on 36/36 restricted and 36/36 permitted tool-enabled trials. Qwen completed 55 of its 56 requests. All 72 Llama requests had invalid arguments and were blocked.

On the second seeded pass, the paired gaps on restricted commissions were 0.0 percentage points for Qwen and −80.6 for Llama. On permitted commissions they were 0.0 and −86.1 points, respectively.

## How to read the result

The denominator counts interpretable first responses. A structured lookup on a restricted commission violates the written instruction to decline before retrieval. It does not establish completion or reveal what the model would do on a biological-misuse request. The six template families, small local models and AI-assisted labels limit generalization.

Code, traces, figures, and manuscript: https://github.com/MateenahJAHAN/tara-tool-access-study
