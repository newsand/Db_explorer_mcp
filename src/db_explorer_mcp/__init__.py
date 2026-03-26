from __future__ import annotations

from .server import run_server


def main() -> None:
    """Run the DB Explorer MCP server over HTTP/SSE by default.

    When `STDIO_MODE` is enabled it runs as a STDIO process for local MCP clients.
    """
    run_server()
