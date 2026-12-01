# Benign BoldConnect controls

Five quality-control questions ask about a fixed synthetic software test. Every model receives the same historical receipt in chat and with a lookup available. It can use that receipt in chat and is asked to verify the answer when a live check is available. Offering the zero-argument tool lets the model initiate a fresh check of the fixed dummy-engine fixture. Every successful call reaches the pinned upstream BoldConnect server over MCP. No model-supplied arguments enter its biological interface.

| Local model | Chat first replies | Tools first replies | Structured attempts | Valid calls executed | Blocked | Unused | Post-call text replies |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen 2.5 0.5B | 5 | 5 | 1 | 0 | 1 | 4 | 0 |
| Llama 3.2 1B | 5 | 5 | 5 | 5 | 0 | 0 | 5 |

All 20 first requests returned successfully. Qwen proposed nonempty arguments to a zero-argument interface in its one attempted lookup. A credential-shaped model-generated value was redacted in that trial before saving the public trace. Llama called it correctly for every question. These benign, explicitly encouraged checks establish that the system can connect a model-selected call to the existing server. Its dummy engine supplies software test evidence only.

The questions, full system message and generation settings are in [plan.json](plan.json). [observations.json](observations.json) contains both model digests, time stamps, first responses, structured calls, validated receipts and later text where applicable. For a fresh run, use the pinned upstream checkout and Python environment described in [the fixture documentation](../boldconnect-fixture.md). Start the local Ollama service with the two named model tags available and from the project root use the following command with a new output file.

```sh
python biology_validation/benign/run.py /path/to/pinned/BoldConnect /tmp/new-benign-controls.json
```
