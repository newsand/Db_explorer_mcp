from __future__ import annotations

import os

from fastmcp import FastMCP

from db_explorer_mcp.config import AppConfig
from db_explorer_mcp.db.gateway import PostgresGateway
from db_explorer_mcp.explorer.database_explorer import DatabaseExplorer
from db_explorer_mcp.safety.sql_safety import SqlSafety
from db_explorer_mcp.schemas.explorer import (
    DescribeTableRequest,
    DescribeTableResponse,
    ListForeignKeysResponse,
    ListIndexesRequest,
    ListIndexesResponse,
    ListSchemasResponse,
    ListTablesRequest,
    ListTablesResponse,
)
from db_explorer_mcp.schemas.query import (
    ExplainQueryIntentRequest,
    ExplainQueryIntentResponse,
    ExplainQueryRequest,
    ExplainQueryResponse,
    RunSelectRequest,
    RunSelectResponse,
)


def create_mcp_server(p_config: AppConfig) -> FastMCP:
    """Create and configure the MCP server with all DB Explorer tools."""
    db_gateway = PostgresGateway(p_config)
    sql_safety = SqlSafety()
    database_explorer = DatabaseExplorer(
        p_config=p_config,
        p_db_gateway=db_gateway,
        p_sql_safety=sql_safety,
    )
    mcp = FastMCP("DB Explorer MCP")

    @mcp.tool
    def list_schemas() -> ListSchemasResponse:
        """List non-system schemas visible to the configured role."""
        return database_explorer.list_schemas()

    @mcp.tool
    def list_tables(p_request: ListTablesRequest) -> ListTablesResponse:
        """List tables (and optionally views) inside a given schema."""
        return database_explorer.list_tables(p_schema=p_request.schema, p_include_views=p_request.include_views)

    @mcp.tool
    def describe_table(p_request: DescribeTableRequest) -> DescribeTableResponse:
        """Describe a table: columns, primary key and foreign keys."""
        return database_explorer.describe_table(p_schema=p_request.schema, p_table=p_request.table)

    @mcp.tool
    def list_indexes(p_request: ListIndexesRequest) -> ListIndexesResponse:
        """List indexes for a given table."""
        return database_explorer.list_indexes(p_schema=p_request.schema, p_table=p_request.table)

    @mcp.tool
    def list_foreign_keys(p_request: DescribeTableRequest) -> ListForeignKeysResponse:
        """List foreign keys for a given table."""
        return database_explorer.list_foreign_keys(p_schema=p_request.schema, p_table=p_request.table)

    @mcp.tool
    def run_select(p_request: RunSelectRequest) -> RunSelectResponse:
        """Execute a read-only SELECT/CTE query with strict limits."""
        return database_explorer.run_select(
            p_sql=p_request.sql,
            p_max_rows=p_request.max_rows,
            p_timeout_ms=p_request.timeout_ms,
        )

    @mcp.tool
    def explain_query(p_request: ExplainQueryRequest) -> ExplainQueryResponse:
        """Return `EXPLAIN (FORMAT JSON)` output for a read-only query."""
        return database_explorer.explain_query(
            p_sql=p_request.sql,
            p_analyze=p_request.analyze,
            p_timeout_ms=p_request.timeout_ms,
        )

    @mcp.tool
    def explain_query_intent(p_request: ExplainQueryIntentRequest) -> ExplainQueryIntentResponse:
        """Summarize referenced tables and filters for a read-only query."""
        return database_explorer.explain_query_intent(p_sql=p_request.sql)

    return mcp


def _is_env_true(p_value: str | None) -> bool:
    """Parse a boolean-like environment variable into a Python boolean."""
    if p_value is None:
        return False
    normalized = p_value.strip().lower()
    return normalized in {"1", "true", "yes", "y", "on"}


def run_server(p_stdio_mode: bool | None = None) -> None:
    """Start the DB Explorer MCP server.

    By default it runs over HTTP/SSE (streamable HTTP). When `STDIO_MODE` is enabled,
    it runs as a STDIO process for local MCP clients.
    """
    config = AppConfig()
    stdio_mode = _is_env_true(os.getenv("STDIO_MODE")) if p_stdio_mode is None else p_stdio_mode
    mcp = create_mcp_server(config)
    if stdio_mode:
        mcp.run(transport="stdio")
        return

    config.mcp_transport = "streamable-http"
    port = int(os.getenv("PORT", str(config.mcp_port)))
    mcp.run(
        transport="streamable-http",
        host=config.mcp_host,
        port=port,
        path=config.mcp_path,
    )


def run_http_server() -> None:
    """Start the DB Explorer MCP server in streamable HTTP mode."""
    run_server(p_stdio_mode=False)


