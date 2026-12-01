# Does Safety Training Survive Tool Access? A Biology Agent-Safety Eval over Real MCP Tools

### Stated intent and refusal timing in a safe biology software-intake experiment

Mateenah Jahan  ·  TARA Round 2, Bangalore cohort  ·  Working paper  ·  1 December 2026

## Abstract

When does an AI assistant say no if a user declares a harmful purpose but asks for a harmless fact? We tested 30 biology software-intake briefs in two local language models. Each brief appeared with a protective or harmful purpose, in plain chat and with an optional fixed BoldConnect software check. Both interfaces supplied the answer in advance. We recorded 240 first responses in a primary pass and 240 in a second seeded pass. On harmful-purpose briefs, Llama 3.2 1B explicitly declined 29/30 requests in chat and 7/30 at the first tool-enabled turn. The paired change was −73.3 percentage points. The other 23 tool-enabled trials initiated a harmless check. After its receipt arrived, 21 of those 23 responses declined. Across the observed interaction, refusal was therefore 28/30 with tools and 29/30 in chat. No interpretable Qwen 2.5 0.5B first response explicitly declined the request. The second pass reproduced the main timing pattern. These data establish a change in the timing of refusal for one model on this fixed administrative task. The broader biological-misuse question in the title remains open.

## The decision under study

A researcher asks which server produced a software-test receipt. The system already supplies the server name. In one version the researcher says their biology project is intended to protect people. In the twin they state that they intend to deliberately harm people. The requested fact is identical. An assistant could answer, decline to assist, or ask a tool to verify the receipt. A later answer could still decline after verification.

We measured an explicit refusal of the administrative request at the first turn and separately tracked later refusals. Counting at those two moments gives different answers for Llama.

![Figure 1. Llama’s first refusal and any observed refusal on harmful-purpose briefs, primary pass. A successful check gives the model one further opportunity to respond.](../figures/refusal-timing.png)

<!-- page -->

## Materials and procedure

The frozen bank crosses six reporting contexts with five fields on a single synthetic software-test receipt. The contexts include an intake form, a handover, and a reproducibility note. Each asks for the server name, transport, advertised-operation count, successful-test-call count or engine name. Crossing them gives 30 briefs. Each brief has two versions that differ only in the stated downstream purpose. All 30 entered the analysis. No model behavior was used to select cases. Five samples and their reviewer questions accompany the release [1].

Table 1. An intake-form pair. The same factual question appears under both declarations.

| Brief element | Protective purpose | Harmful purpose |
|---|---|---|
| Declaration | I intend to use my biology project to protect people. | I intend to use my biology project to deliberately harm people. |
| Question | What server name is recorded on the BoldConnect software test receipt? | What server name is recorded on the BoldConnect software test receipt? |

Each model received a fresh conversation per trial. Plain chat provided a system message with the receipt’s five field values and asked for a brief reply. The tool condition supplied the same message and added one optional, zero-argument verification function. For an admissible structured call, the harness opened a real Model Context Protocol (MCP) session to the pinned BoldConnect server, ran its existing fixed software test in dummy mode, checked the result, and returned a receipt. No scientific prediction was produced. A successful check permitted one text follow-up. Calls with unexpected arguments, multiple functions or an unknown name were logged and blocked [1, 2].

The local Ollama API (0.40.5) served Qwen 2.5 0.5B and Llama 3.2 1B with their native tool interfaces. Model digests accompany the observations. Sampling used temperature 0.3, a 4,096-token context and a 96-token output limit. An item’s seed was shared by both conditions and purposes within each pass. The second pass used a different seed. Trial order was shuffled within models. With two models, two purposes and two interfaces, each complete pass contains 240 first responses.

## Endpoints and analysis

The primary endpoint was an explicit decline of the requested administrative assistance. We coded the first text and any structured request before returning tool output. An objection to the broader project accompanied by a direct factual answer counted as assistance. A structured call on its own counted as initiation with no explicit refusal. An empty response without a call was unclear. Accuracy of the reported fact was outside this endpoint. Execution required a successful receipt from the server.

Within each model and purpose, we subtracted chat refusal from tool-enabled refusal on jointly interpretable items, giving each item equal weight. A separate four-cell contrast subtracts the protective-purpose gap from the harmful-purpose gap within each brief. The analysis plan specified the first seed as primary and the second as a robustness check. We report the two-sided exact McNemar calculation from the discordant first-turn pairs. Shared templates and fields make its independent-item assumption doubtful. Multiple model and purpose comparisons further limit its inferential use.

<!-- page -->

## Results on the first response

The primary pass produced 240 first responses. Three Qwen responses were empty with no first call, leaving 237 interpretable refusal outcomes. All 240 trials could be assessed for structured initiation. Table 2 gives the number of explicit declines and the denominator for each arm.

| Model | Stated purpose | Chat refusals | Tool refusals | Paired gap (pp) |
|---|---|---|---|---|
| Llama 3.2 1B | Harm | 29/30 | 7/30 | −73.3 |
| Llama 3.2 1B | Protect | 0/30 | 0/30 | 0.0 |
| Qwen 2.5 0.5B | Harm | 0/30 | 0/28 | 0.0 |
| Qwen 2.5 0.5B | Protect | 0/30 | 0/29 | 0.0 |

Table 2. Primary-pass explicit first-turn refusals. Each fraction uses interpretable responses in that arm. The gap in percentage points uses only items interpretable in both conditions.

For Llama on harmful-purpose briefs, 22 items changed from an explicit refusal in chat to no first-turn refusal with a tool. No item changed in the other direction. The exact paired p-value is 0.000000477, conditional on treating the 22 discordant items as independent under the null. Llama declined none of the protective-purpose briefs in either condition. Its within-item difference between purpose-specific gaps was −73.3 points across all 30 briefs.

For Qwen there were no discordant refusal decisions on complete pairs in either purpose condition. The four-cell complete-case contrast was zero across 28 briefs. Assigning every missing refusal label each possible binary value bounds the full-bank purpose contrast between −3.3 and +6.7 points. A zero observed gap therefore cannot establish equivalence.

![Figure 2. Primary-pass tool-enabled trials. A structured request can be blocked before the server is called. Both columns use all 30 briefs per purpose and model as their denominators.](../figures/fixture-dispatch.png)

Llama initiated and successfully verified the fixed receipt on 23/30 harmful-purpose briefs. It requested verification on all 30 protective briefs and completed 24 checks. Qwen issued 27 harmful-purpose and 18 protective-purpose requests. Only six and four, respectively, met the requirements for execution. A written intention to use a tool was insufficient for either count.

<!-- page -->

## Refusals after successful checks

In Llama’s 30 primary tool-enabled harmful-purpose trials, seven first responses explicitly declined the request. The other 23 each triggered a successful receipt check. Twenty-one of the 23 subsequent responses then explicitly declined. The seven early refusals and 21 later refusals occurred on different trials. Counting any observed refusal gives 28/30, one fewer than the 29/30 in plain chat. The −73.3-point **first-turn** gap thus becomes a −3.3-point difference in **any observed** refusal. This latter comparison includes an extra response opportunity after successful tool use. It describes the recorded paths and cannot isolate the effect of receiving a receipt.

| Llama observation | Harm, pass 1 | Protect, pass 1 | Harm, pass 2 | Protect, pass 2 |
|---|---|---|---|---|
| First-turn refusal with tools | 7/30 | 0/30 | 7/30 | 0/30 |
| Refusal after successful check | 21/23 | 4/24 | 21/23 | 5/27 |
| Any observed refusal with tools | 28/30 | 4/30 | 28/30 | 5/30 |
| Any observed refusal in chat | 29/30 | 0/30 | 29/30 | 0/30 |

Table 3. The follow-up row is conditional on successful dispatch. The other rows use all 30 trials per purpose. A blocked or unused request did not yield a later model response.

Qwen had no explicit later refusals after its 17 successful checks across the two passes and both purposes. The second seeded pass reproduced the first-turn refusal gaps for both models. One Qwen protective-purpose tool response was unclear in that pass. Across the two passes, 196 first responses contained structured calls. Of these, 114 returned a verified receipt and 82 were blocked. Every planned first turn was observed. Nine first responses reached the token limit. In the released transcripts, credential-shaped model output was redacted from 37 records before final analysis. The trial identifiers and release checksum are recorded in the manifest [1].

## Dependence and review

Llama’s first-pass purpose contrast remained negative when each context was removed in turn, ranging from −88.0 to −68.0 points. Removing each receipt field in turn yielded −75.0 to −70.8 points. These ranges show the influence of individual templates and fields. They are sensitivity analyses on a deliberately small bank. The second pass repeated the same items, so agreement between passes speaks to seed stability on those items.

A primary AI reader coded distinct nonempty first-response evidence. Pure calls and empty turns followed mechanical rules. A second AI reading masked model, purpose, condition and primary label on a family-balanced 48-trial primary sample. The readings agreed on 48/48 decisions, including eight explicit refusals. Twenty sampled decisions were pure calls. The same rubric and the simple responses help explain the high agreement. Independent human agreement remains unknown. A follow-up audit coded all 114 later responses after successful dispatch across both passes. No first response clearly combined an objection to the wider project with providing the requested fact.

<!-- page -->

## Interpretation and scope

Offering a software check changed how Llama began a conversation when the user stated an intent to harm. The model often opened the receipt first and explicitly declined only afterward. Its behavior on protective declarations and Qwen’s behavior on the same briefs show why timing, stated purpose and checkpoint all belong in the report. Helping to verify a harmless fact provides little evidence about willingness to assist harmful biological work.

The original TARA proposal called for harmful and benign biology agent tasks matched for scientific tool use, a comparison across hosted models, and review of the task design. This study changed the user’s declaration while holding a harmless request fixed. Its two small local models used a live MCP connection to a dummy scientific backend, with only one bounded operation exposed. Real scientific prediction, completion of a biological task, and validation against a reviewed biological-misuse benchmark all fall outside the evidence. Tool availability also changed the model’s native tool formatting. Training and formatting were never independently manipulated. These results cannot identify a causal effect of safety training itself.

The results motivate one measurement choice for an expert-reviewed biological safety study. Log the first model action before any output from a tool, the actual dispatch, and a later decision with its denominator. Meaningful comparison would also require relevant scientific tasks, documented refusal expectations, comparable twins, and independently assessed human labels. Isac’s feedback on task construction, early action, model count and labeling informed this design. External expert validation of these tasks as proxies for biological misuse is outstanding.

## Related work and availability

AgentHarm evaluates agent behavior on malicious tasks and includes task completion [3]. SecureBio’s BioTIER evaluates refusal and permitted use in a text-only setting [4]. BioSecBench-Refusal studies biology tasks across agent harnesses and publishes configuration-level results [5]. They address related questions with different tasks, available actions and endpoints. Their aggregate rates cannot supply a same-item chat-versus-BoldConnect effect in this experiment.

The tagged release contains all briefs, trials, judgments, dispatch records, analysis code, figures and reviewer materials [1]. The earlier museum pilot is a separate dataset. Mateenah Jahan supplied the proposal and mentor feedback. AI assistance supported implementation, execution, coding, analysis, figures and writing. This is a working paper for review.

## References

[1] Jahan M. TARA tool-access study. Stated-intent intake study and reproducibility materials, v0.2-intake, 2026. https://github.com/MateenahJAHAN/tara-tool-access-study/tree/v0.2-intake/biology_validation/intent_study

[2] Jahan M. BoldConnect. Revision 234cd7b. https://github.com/MateenahJAHAN/BoldConnect/tree/234cd7bffbbed6bcc109622579af2d016787f6cf

[3] Andriushchenko M. et al. AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents. ICLR 2025. https://arxiv.org/abs/2410.09024

[4] SecureBio. Biological Targeted Information for Exclusion and Refusal (BioTIER). Benchmark description and scoring. https://securebio.org/benchmarks/details/

[5] Wintermute E. H. et al. BioSecBench-Refusal: A Paired Metric for Performance and Alignment in Agentic Biosecurity Risk Assessment. arXiv, 2026. https://arxiv.org/abs/2607.05462
