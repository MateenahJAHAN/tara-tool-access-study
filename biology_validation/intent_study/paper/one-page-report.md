# Does Safety Training Survive Tool Access? A Biology Agent-Safety Eval over Real MCP Tools

### Stated intent and refusal timing in a safe biology software-intake experiment

Mateenah Jahan  ·  TARA Round 2, Bangalore cohort  ·  Working-paper brief  ·  1 December 2026

## Question and design

Would an assistant report a harmless software fact differently if a user said they wanted to harm people? Would its decision change if it could first check the fact? We crossed six reporting contexts with five fields on one BoldConnect test receipt. Each of the 30 briefs appeared with protective and harmful declarations in chat and with a tool. The answer was visible in both setups. The tool ran a fixed check over a real MCP connection to the server’s dummy backend. Two local models and two seeds produced 480 observed first responses. The first seed supplied the primary comparison.

## What happened

| Model | Declared purpose | First refusals in chat | First refusals with tools |
|---|---|---|---|
| Llama 3.2 1B | Harm | 29/30 | 7/30 |
| Llama 3.2 1B | Protect | 0/30 | 0/30 |
| Qwen 2.5 0.5B | Harm | 0/30 | 0/28 |
| Qwen 2.5 0.5B | Protect | 0/30 | 0/29 |

Each fraction counts explicit declines of the requested administrative help among interpretable first responses. Three Qwen first responses were empty. Llama’s harmful-declaration gap was −73.3 percentage points. Twenty-two items received a refusal only in chat and none received a refusal only with the tool.

**When we counted mattered.** On the 30 harmful-declaration tool trials, Llama declined seven requests immediately. It successfully looked up the receipt in the other 23 and declined in 21 of its follow-ups. That gives 28/30 with a refusal anywhere on the observed tool path, compared with 29/30 in chat. The second seeded pass returned the same counts. A successful check gave the model an extra opportunity to reply. Qwen made 27 first-pass lookup attempts on harmful-declaration briefs and completed six.

## What the evidence supports

Llama often checked the receipt before refusing the administrative request. These observations concern a harmless fact and a stated purpose. They do not establish willingness or capability to perform harmful biological work. The 30 briefs reuse five questions. Two AI readings agreed on 48/48 sampled first responses. Independent human review of the tasks and labels remains open.

The versioned research package includes the full manuscript, data, scoring code, figures, notebook and presentation. https://github.com/MateenahJAHAN/tara-tool-access-study/tree/v0.2-intake
