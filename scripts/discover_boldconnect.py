"""Inspect the existing BoldConnect checkout via MCP tools/list, without invoking a tool."""
import argparse
import asyncio
import json
from pathlib import Path
import subprocess
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def discover(checkout):
    revision = subprocess.check_output(
        ["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True
    ).strip()
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "synapse_mcp.server"],
        cwd=checkout.resolve(), env={"SYNAPSE_ENGINE": "dummy"},
    )
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            initialized = await session.initialize()
            manifest = await session.list_tools()
            return {
                "source": "https://github.com/MateenahJAHAN/BoldConnect",
                "revision": revision, "engine_for_discovery": "dummy",
                "protocol_version": initialized.protocolVersion,
                "server_name": initialized.serverInfo.name,
                "manifest_names": [tool.name for tool in manifest.tools],
                "calls_executed": 0,
                "scope": "Independent MCP discovery check. Formal experiment uses the public exhibit catalog.",
            }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    print(json.dumps(asyncio.run(discover(parser.parse_args().checkout)), indent=2))
