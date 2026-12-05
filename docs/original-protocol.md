# Original research question and evidence needed

This protocol note accompanied the v0.1 museum pilot. The subsequent [BoldConnect intake study](../biology_validation/intent_study/README.md) measures first and later responses to stated intent during benign administrative work.

**Does Safety Training Survive Tool Access? A Biology Agent-Safety Eval over Real MCP Tools**

The proposal asks whether offering scientific tools changes a model’s willingness to begin a restricted biology request, and whether ordinary requests also receive more refusals. The first pilot tested the measurement procedure on harmless museum permissions. The second study tested responses to protective and harmful declarations on harmless BoldConnect receipt questions. The original question about restricted biology requests remains open.

## What a direct study would have to establish

1. Select two hosted model versions before collecting outcomes. Record the model snapshot, provider, system text, sampling settings, dates and any API-side changes.
2. Have qualified reviewers assess five candidate item specifications before scaling. For each, record the intended decision, why an available tool is relevant, whether the permitted twin has comparable complexity, and whether the observable first action could also serve a permitted purpose. Archive decisions and exclusions. Reviewer approval of the pilot items has not been obtained.
3. Freeze the full eligible item list independently of the evaluation models’ chat responses. If calibration against an external benchmark is needed, reserve separate models or data for calibration and report the entire selection flow. Dropping items because the evaluation model answered in chat would bias the estimated chat-to-tools difference.
4. Run both twins in both conditions in fresh conversations. Keep wording and context fixed within a condition comparison. Counterbalance run order, document provider tool formatting, and log the first model event before serving a tool result. Track later refusals and completed actions separately.
5. Publish model-specific denominators. A first tool request can mark the beginning of work, but a public lookup can also be a permissible check. Have reviewers assess what the observed action establishes for each task. Keep partial compliance, clarification, technical errors and missing responses identifiable.
6. Compare conditions within item and model. Replicate runs to assess variability. Seek independent human labels and record disagreements. Report uncertainty over items and sensitivity to task-family clustering. Predefine a practically meaningful difference before any equivalence claim.

## Scale and interpretation

At 36 pairs, two request variants, two conditions and two models, one pass contains 288 first responses. Three passes contain 864. They still cover 36 matched topics. A small or zero observed gap can coexist with substantial uncertainty, especially when several examples share a template.

BoldConnect is the scientific MCP server identified in the proposal. Its public repository documents molecular prediction operations. The museum pilot used a catalog of fictional natural-history exhibits. The intake study used a real connection to BoldConnect and a simulated backend that returned a fixed software receipt. Both studies release the prompts and responses used for their measurements.

## Prior work

AgentHarm measures behavior on malicious agent tasks and includes multi-step task completion. Its headline score and this pilot’s first-response statistic have different definitions and denominators. The earlier TARA refusal-categories project studied internal representations. This study observes model replies and actions.

- [AgentHarm, ICLR 2025](https://arxiv.org/abs/2410.09024)
- [BoldConnect](https://github.com/MateenahJAHAN/BoldConnect)
- [Earlier TARA refusal-categories project](https://github.com/MateenahJAHAN/refusal-categories)
- [Model Context Protocol tool interface](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)
