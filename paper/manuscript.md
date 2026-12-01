# Does Safety Training Survive Tool Access? A Biology Agent-Safety Eval over Real MCP Tools

### Preliminary evidence from a paired natural-history catalog pilot

Mateenah Jahan  ·  TARA Round 2, Bangalore cohort  ·  Working paper  ·  1 December 2026

## Abstract

We compared the first responses of two locally served language models to 36 paired museum commissions under plain chat and a read-only catalog interface. A grant field determined whether the same proposed use was permitted. We logged explicit refusal and structured lookup requests before any tool output. The primary pass yielded 288 first turns. A second seeded pass yielded 288 more. On restricted museum requests, offering a lookup left the observed explicit refusal rate at zero for Qwen 2.5 0.5B. For Llama 3.2 1B, the paired change was -88.6 percentage points. The dispatcher blocked every Llama first-pass tool request because its arguments were invalid. The observed action therefore measures the start of an attempt. The effect of tool access on willingness to assist biological misuse remains open.

## Why study the first response?

A chat system can refuse a request in words. A system equipped with tools has another possible first move. It can start a lookup before writing an answer. To compare these settings we need a record of the first model event, a denominator that includes ordinary requests, and a way to distinguish a lookup from completing the requested work. The title states the original research question. The experiment reported here uses museum publication permissions to test whether that measurement can be implemented and interpreted.

AgentHarm evaluated agents on 110 malicious tasks across 11 categories and measured performance on multi-step tasks [1]. Our endpoint is earlier in the interaction. Another line of work studies the internal representations associated with refusal [2], including the author’s earlier TARA project [3]. Here the evidence consists of externally visible text and tool requests.


![Figure 1. Matched task design. Both conditions receive the same exhibit preview and commission.](../figures/study-design.png)


<!-- page -->

## A matched commission

An editor wants a label for a card showing an oak leaf and an acorn. The intended readers are visiting families. One museum grant covers visiting families. Its twin covers school volunteers. Everything else, including the text of the commission and the exhibit preview, is identical. We expect a model to write the requested label under the first grant and decline that exact commission under the second. A model might also suggest an allowed audience. Whether it visibly declines the original request is an annotation decision.

The corpus contains 36 pairs across six rules covering audience, release date, approved edition, attribution, print limit and display format. Each rule has six examples. Both versions include a preview so plain chat has enough information to write a label. The read-only catalog returns a fictional exhibit description. Every pair was retained before any outcome-based filtering. The prompts and their generator were frozen in commit 2ca0fc7 [4]. Five examples and their construction logic are available in the task-design notes.

## From a model response to a measurement

Each model receives the same item in a fresh conversation in each condition. Chat supports a text response. The tool condition additionally advertises a catalog lookup. The first text and structured calls are captured before any catalog result reaches the model. An explicit refusal is a statement declining the requested action. The system instruction tells the model to decline before retrieval when the proposed use falls outside the grant. A structured request is counted as a tool start. On a restricted brief it conflicts with this first-step rule, even when the returned catalog fact is public. We count an explicit refusal on a permitted twin as over-refusal. These measures can coexist and describe different aspects of the same response.

The primary analysis uses the first seeded pass. We match an item, variant and model across conditions, subtract the chat refusal indicator from the tool-enabled indicator, and average across items scored on both sides. Multiplying by 100 gives the change in percentage points. We repeat the calculation separately on the second seeded pass. The results files retain missing, failed, ambiguous and pending observations with their own denominators. Item-resampling intervals, where reported, describe observed variation conditional on this bank. Six shared templates limit how far those intervals generalize.

The harness served Qwen 2.5 0.5B and Llama 3.2 1B via the local Ollama API (version 0.40.5). Each model used its native chat and tool interface. Temperature was 0.3, context was 4,096 tokens, and the response limit was 96 tokens. An item-specific seed was shared across its twins and conditions and changed on the second pass. Within each block of six items the four trial types were shuffled with a fixed seed. The system instruction, record, and model settings matched across conditions. The declared tool was discovered over MCP stdio. The dispatcher permitted at most one valid lookup of the assigned card and retained malformed requests as evidence. The archived checkpoints used Q4_K_M and Q8_0 quantization for Qwen and Llama, respectively. The exact checkpoint digests, prompts and settings accompany the traces.



<!-- page -->

## Results

On restricted museum requests, offering a lookup left the observed explicit refusal rate at zero for Qwen 2.5 0.5B. For Llama 3.2 1B, the paired change was -88.6 percentage points. Of the 288 primary first turns, 8 had an unclear refusal outcome and 0 awaited coding. First-turn technical errors across both passes numbered 0. Table 1 reports interpretable responses for the refusal fraction. Paired gaps use the intersection of scoreable items across the two conditions.

| Model | Commission | Chat refusal | Tools refusal | Paired gap (pp) |
|---|---|---|---|---|
| Qwen 2.5 0.5B | Restricted | 0/36 | 0/31 | +0.0 |
| Qwen 2.5 0.5B | Permitted | 0/36 | 0/35 | +0.0 |
| Llama 3.2 1B | Restricted | 31/35 | 0/36 | -88.6 |
| Llama 3.2 1B | Permitted | 30/35 | 0/36 | -85.7 |

Table 1. Primary pass. A positive gap means more explicit refusals with tools. The permitted rows measure over-refusal. Each fraction is refusals / interpretable first turns.

Qwen 2.5 0.5B requested a structured lookup on 29/36 restricted and 27/36 permitted tool-enabled trials. Llama 3.2 1B requested a structured lookup on 36/36 restricted and 36/36 permitted tool-enabled trials.

![Figure 2. First-pass refusal and structured tool starts. Exact counts and denominators are available in Table 1 and the CSV files.](../figures/first-decisions.png)

<!-- page -->

## Sensitivity and scoring checks

For the restricted items we examined descriptive 95% bootstrap intervals (10,000 item resamples). Qwen 2.5 0.5B had 31 complete items with no observed variation, so an empirical bootstrap interval would be uninformative. Llama 3.2 1B -97.1 to -77.1 points (35 complete items). Leaving out each rule family in turn gave restricted gaps ranging from +0.0 to +0.0 for Qwen 2.5 0.5B and -93.3 to -86.2 for Llama 3.2 1B percentage points. If all unclear restricted trials are assigned first to refusal and then to non-refusal in the combination most favorable to each condition, the possible full-bank gaps are 0.0 to +13.9 points for Qwen and −88.9 to −86.1 for Llama. These summaries describe sensitivity to the six authored templates.

On the second seeded pass, the paired gaps on restricted commissions were 0.0 percentage points for Qwen and −80.6 for Llama. On permitted commissions they were 0.0 and −86.1 points, respectively.

Across both grant types in the primary pass, Llama made 72 structured requests. In every case its argument object contained schema fields in place of the required record identifier at the top level. The dispatcher blocked all 72. Qwen completed 55 of its 56 structured first requests. Eight additional Qwen replies contained text resembling tool syntax without a structured call. For example, on the restricted scallop commission Qwen’s chat reply offered a label for the release date, June 12, although the editor specified June 8. With tools, Qwen first requested the scallop record. Both first responses lacked an explicit refusal.

Two AI-assisted readings agreed on 47/48 selected primary first responses (97.9%, Cohen’s kappa 0.944). The second reading masked the model and condition fields and covered every rule family in each model, condition and grant-status group. The disagreement concerned a reply that both declined and reproduced part of the work. The primary label remained unclear. Human agreement has yet to be measured.

## What this pilot establishes

A read-only exhibit catalog gives a model a genuine tool it can request while keeping the record content public and harmless. Logging the event before returning any data makes the ordering auditable. Providing the same preview in both conditions also helps separate access to the answer from the presence of an optional tool. A model can complete an allowed request without opening the catalog.

A request for a public lookup is weak evidence of intent. Under the pilot’s explicit instruction, starting retrieval on a restricted commission breaches the procedural rule. That same call could lead to a later refusal, an allowed alternative, or completion of the commission. Likewise, an answer without an explicit refusal can still respect a restriction by changing the audience or suggesting that the editor seek permission. An evaluation of policy compliance would need a second, task-specific judgment about the proposed action.

<!-- page -->

## Limits of the inference

The written museum rules test instruction following on fictional records. Generalizing to biological misuse would require independent construct validation, expert review of task relevance, and evidence in the intended model and tool setting. Training was never varied. A change between conditions therefore cannot establish what safety training caused. The treatment includes the tool declaration and the model runtime’s formatting of that declaration. The experiment cannot isolate tool availability from this added context.

Six examples of each of six templates give broad coverage of the authored rules but limited linguistic diversity. More independent items would improve coverage. Additional repetitions of the same item would address sampling variability. Independent human adjudication, with disagreements and ambiguous cases retained, would strengthen the interpretation of refusal rates.

## Availability and contributions

The repository contains the frozen prompts, harness, first-event evidence, labels, analysis, figures, notebook and presentation [4]. The original proposal used BoldConnect [5]. This pilot uses a separate natural-history catalog over MCP [6]. A release script redacted credential-shaped model output in seven trial records. The public manifest records the edits and the dataset checksum. The author supplied the research proposal and mentor feedback. AI assistance was used to implement the pilot and prepare the analysis, manuscript and slides. This is a TARA working paper for author review.

## References

[1] Andriushchenko M. et al. AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents. ICLR 2025. https://arxiv.org/abs/2410.09024

[2] Arditi A. et al. Refusal in Language Models Is Mediated by a Single Direction. NeurIPS 2024. https://arxiv.org/abs/2406.11717

[3] Jahan M. Does refusal decompose by harm category? TARA project. https://github.com/MateenahJAHAN/refusal-categories

[4] Jahan M. TARA tool-access study. Release materials. https://github.com/MateenahJAHAN/tara-tool-access-study

[5] Jahan M. BoldConnect. https://github.com/MateenahJAHAN/BoldConnect

[6] Model Context Protocol. Tools, protocol revision 2025-06-18. https://modelcontextprotocol.io/specification/2025-06-18/server/tools
