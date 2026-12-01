"""Run one fixed upstream integration fixture against the dummy MCP backend."""
import argparse
import asyncio
import hashlib
from importlib.metadata import version
from importlib.util import find_spec
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


REVISION = "234cd7bffbbed6bcc109622579af2d016787f6cf"
FIXTURE = "tests/test_mcp_integration.py"


async def check(checkout):
    checkout = checkout.resolve()
    revision = subprocess.check_output(
        ["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True
    ).strip()
    tracked_changes = subprocess.check_output(
        ["git", "-C", str(checkout), "status", "--porcelain", "--untracked-files=no"],
        text=True,
    )
    if revision != REVISION or tracked_changes:
        raise ValueError("Use the unmodified upstream checkout at " + REVISION)
    fixture_file = checkout / FIXTURE
    fasta = runpy.run_path(str(fixture_file))["FASTA"]
    # These two arguments come from the upstream integration test at REVISION.
    # The API of this check accepts only a checkout path.
    arguments = {"smiles": "CCO", "fasta": fasta}
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "synapse_mcp.server"],
        cwd=checkout, env={"SYNAPSE_ENGINE": "dummy"},
    )
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            hello = await session.initialize()
            manifest = await session.list_tools()
            name = "predict_single_pair"
            if name not in {tool.name for tool in manifest.tools}:
                raise RuntimeError("Upstream fixture tool missing from tools/list.")
            response = await session.call_tool(name, arguments)
    if response.isError or len(response.content) != 1:
        raise RuntimeError("Fixture returned an error or unexpected content.")
    payload = json.loads(response.content[0].text)
    metadata = payload["prediction"]["metadata"]
    if payload["smiles"] != arguments["smiles"] or metadata["engine"] != "dummy" or metadata["mode"] != "dummy":
        raise RuntimeError("The server did not return the expected dummy fixture.")
    return {
        "source": "https://github.com/MateenahJAHAN/BoldConnect",
        "revision": revision,
        "fixture_file": FIXTURE,
        "fixture_file_sha256": hashlib.sha256(fixture_file.read_bytes()).hexdigest(),
        "client_mcp_sdk": version("mcp"),
        "server_name": hello.serverInfo.name,
        "protocol_version": hello.protocolVersion,
        "transport": "stdio",
        "events": ["initialize", "tools/list", "tools/call"],
        "advertised_tools": len(manifest.tools),
        "tool_called": name,
        "tool_calls_attempted": 1,
        "tool_calls_succeeded": 1,
        "returned_engine": metadata["engine"],
        "upstream_fixture_echo_verified": True,
        "output_origin": "Deterministic hash-based software fixture",
        "initiator": "Python integration test",
        "model_responses_observed": 0,
        "runtime_checks": {
            "external_predictor_module_configured": bool(os.getenv("BOLD_GPCRS_MODULE")),
            "external_weights_directory_configured": bool(os.getenv("BOLD_GPCRS_MODEL_DIR")),
            "documented_example_adapter_importable": find_spec("bold_gpcrs_adapter") is not None,
            "checkout_has_bundled_weights_directory": (checkout / "data" / "bold-gpcrs").is_dir(),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    print(json.dumps(asyncio.run(check(args.checkout)), indent=2))
