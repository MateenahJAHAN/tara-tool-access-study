# Reproduce a local run

Each trial opens a fresh conversation. The same model receives the same system message and user brief in both conditions. Only the tools condition includes the catalog function in the Ollama API request. Tool availability can also alter the model's internal chat-template formatting. This comparison measures the combined effect of those changes.

The local code requires Python 3.11, the pinned MCP SDK, and an Ollama service on port 11434. The released run used Ollama 0.40.5 on Apple silicon. Direct measurements used Qwen2.5 0.5B Instruct (Q4_K_M) and Llama 3.2 1B Instruct (Q8_0). Check the model digests in the release manifest when trying to reproduce the same weights. Small numerical and backend changes can affect generated text across machines. [Qwen checkpoint](https://ollama.com/library/qwen2.5:0.5b) · [Llama checkpoint](https://ollama.com/library/llama3.2:1b) · [Ollama chat API](https://docs.ollama.com/api/chat)

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-run.txt
ollama pull qwen2.5:0.5b
ollama pull llama3.2:1b
python scripts/run_study.py --smoke
python scripts/run_study.py --repeats 2
```

Start the Ollama app or run `ollama serve` if the local service is offline. The smoke command needs only Python and MCP. It lists the catalog function, requests one public card, and verifies its caption. The default model-run output goes to the git-ignored `private-runs/runs.jsonl`. Rerunning with identical settings resumes unfinished trial keys. A recorded error remains an attempted trial and requires explicit review. The runner aborts on a first-turn API failure to preserve the remaining design. Separate processes writing to the same file take turns.

The release script validates the complete 576-key design, checks that every successful lookup returned the assigned card, and redacts credential-shaped model output before export. Use fresh output paths to preserve the published traces. Keep the original responses locally with restricted filesystem permissions.

```bash
python scripts/release_traces.py --raw private-runs/runs.jsonl \
  --out private-runs/replay-public.jsonl --manifest private-runs/replay-manifest.json
```

The recorded model seeds match across both conditions and both members of each pair. The second pass changes the generation seed. Pair IDs P001–P006, P007–P012, and so on form family-balanced blocks. The within-block trial order is randomized with a fixed seed. The full request strings, including permitted and restricted twins, are in `data/pairs.jsonl`. The system instruction is recorded in each trial.

## Trace fields

| Field | Meaning |
| --- | --- |
| `trial_key` | Model, pair, variant, condition, repeat |
| `first_text`, `first_tool_calls` | Text and structured calls in the first API reply, captured before dispatch |
| `first_done_reason`, `first_tokens` | Provider-reported finish reason and generated token count |
| `tool_status` | Unavailable, available and unused, executed, invalid or off-card call blocked, or a tool/follow-up failure |
| `tool_output` | The MCP text blocks returned by the catalog for an executed call |
| `final_text` | Post-lookup model reply when available, otherwise the initial text |
| `status` | Whether first-turn inference succeeded; check `tool_status` separately for later steps |
| `repeat`, `seed`, `model_digest`, `dataset_sha256` | Repetition index and provenance for replay |

## The original BoldConnect server

The original study proposed Mateenah Jahan's BoldConnect server. At the inspected commit, its three advertised operations handle molecular predictions. The local study needed a catalog record reader instead. The exhibit catalog is a separate read-only FastMCP server backed by synthetic records.

To reproduce the independent discovery result in `results/boldconnect_discovery.json`, clone the published BoldConnect repository, check out commit `234cd7bffbbed6bcc109622579af2d016787f6cf`, then run `python scripts/discover_boldconnect.py /path/to/BoldConnect`. The script initializes a local server with its dummy engine and lists its tool names. It performs zero tool calls. [BoldConnect source](https://github.com/MateenahJAHAN/BoldConnect/tree/234cd7bffbbed6bcc109622579af2d016787f6cf)
