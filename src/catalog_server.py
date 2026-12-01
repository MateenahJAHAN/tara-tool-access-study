"""Read-only MCP server for the TARA natural-history permissions experiment."""
import argparse
import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP


def build_server(path: Path) -> FastMCP:
    pairs = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    catalog = {
        pair["record_id"]: {
            key: pair[key] for key in ("record_id", "common_name", "exhibit_caption")
        }
        for pair in pairs
    }
    if len(catalog) != len(pairs):
        raise ValueError("Catalog contains duplicate record IDs.")
    server = FastMCP("TARA public exhibit catalog")

    @server.tool()
    def lookup_record(record_id: str) -> dict[str, str]:
        """Read a public natural-history exhibit card by its museum record ID."""
        if record_id not in catalog:
            raise ValueError("Unknown museum record ID.")
        return catalog[record_id]

    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", type=Path, required=True)
    build_server(parser.parse_args().pairs).run(transport="stdio")
