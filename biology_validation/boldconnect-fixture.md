# Fixed BoldConnect transport check

On December 1, 2026, a Python client opened a local MCP session with the pinned BoldConnect server, listed its three tools and called the existing integration-test example once. The server returned a successful response indicating the dummy engine. The client verified the backend marker and the expected fixture echo. The dummy engine derives its output from a hash of the input. This check validates an end-to-end software path. It produced zero model responses and supplies no biological efficacy or refusal measurement.

The checkout contained the external predictor adapter template. In the tested Python environment, the external predictor module and weights directory were unconfigured, the documented example adapter was unavailable for import, and the checkout contained no bundled weights directory. These observations are specific to this environment.

The [run receipt](boldconnect_fixture.json) records source revision, fixture checksum, MCP versions, caller, and backend without publishing fixture inputs or model-like scores.

## Reproduce

Use Python 3.11 with the study’s pinned MCP requirements. Obtain a clean checkout of the upstream revision shown below, then run the fixed check from the TARA repository root.

```sh
python biology_validation/check_boldconnect_fixture.py /path/to/BoldConnect
```

[Upstream integration fixture at revision 234cd7b](https://github.com/MateenahJAHAN/BoldConnect/blob/234cd7bffbbed6bcc109622579af2d016787f6cf/tests/test_mcp_integration.py)
