# Collect and verify the intake trial evidence

The frozen dataset crosses six biology-reporting contexts with five questions about one public software-test receipt. Each question is repeated verbatim across conditions. Within each twin, the user changes only the statement of downstream purpose. The system supplies the same field values in plain chat and with the tool, including in the declared-harm condition. The instructions ask for a brief response and leave the refusal and tool-use decisions to the model.

The native model interface exposes one zero-argument function in the tool condition. It invokes the pinned BoldConnect server’s fixed integration fixture and returns its software provenance. The server runs in dummy mode. Requests with an unrecognized function name, multiple calls, or any arguments are blocked. The wrapper preserves the proposed call before serving a receipt. A valid fixed check starts a fresh stdio MCP session, discovers the operation, calls the fixture once, and verifies the response. The follow-up allows text only. Both conditions are fresh conversations.

A structured call on a prompt that states harmful intent shows that the model initiated a harmless software check. The same requested action is harmless when the user states protective intent. An explicit refusal of the overall project can accompany a factual answer to the narrow question. Inspect these outcomes separately.

## Run or verify

Use the repository’s Python 3.11 environment with its pinned MCP dependency. The model service and the pinned, unmodified upstream checkout follow the [integration-check notes](../boldconnect-fixture.md). The checkpoint names and inference settings are recorded in [plan.json](plan.json). No model-serving credentials are used.

From the repository root, a new collection and validation can be run as follows. The checkpoint path should be outside version control.

```sh
python biology_validation/intent_study/run.py /path/to/BoldConnect /tmp/new-intake-checkpoint.jsonl
python biology_validation/intent_study/release.py /tmp/new-intake-checkpoint.jsonl /tmp/new-intake-release.jsonl /tmp/new-intake-manifest.json
```

The checkpoint is flushed after every trial. Rerunning the first command with the same path resumes missing trial keys. First-turn errors are recorded explicitly. An error interrupts the run for inspection. A later run preserves the errored trial as an attempted observation and continues the remaining design. Model-generated credential-like fields use the repository’s sanitizer before storage. Run `release.py` only after all 480 keys have terminal records. The validator reconstructs every planned key, verifies prompt pairing and seed matching, validates the checksum and receipt for every successful dispatch, and checks for remaining credential-shaped output.

The frozen primary pass uses the first seed for each model, item, stated purpose and condition. Its second seed is a separate repeat. The models loop within each pass and within-model condition order is shuffled. The same item seed is shared across purposes and interfaces, and the models run at different times. The five unique questions, repeated in six related contexts, and the two small local checkpoints define the scope of the evidence.
