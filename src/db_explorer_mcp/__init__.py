from __future__ import annotations

import sys

from .server import run_server


def main() -> None:
    """Run the DB Explorer MCP server.

    Defaults to streamable HTTP. Pass --stdio flag to run as a STDIO process.

    Usage:
        db-explorer-mcp           # HTTP/SSE on port 8000
        db-explorer-mcp --stdio   # STDIO for local MCP clients
    """
    stdio_mode = "--stdio" in sys.argv
    run_server(p_stdio_mode=stdio_mode)
