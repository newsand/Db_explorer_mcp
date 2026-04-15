# Architecture

## Components

- **FastMCP server**
  - Declares tools and their Pydantic request/response schemas
  - Loads config from environment
  - Owns lifecycle

- **DB gateway**
  - Connects to Postgres using a DSN
  - Executes queries exclusively under read-only transaction
  - Applies timeouts and row limits

- **Safety layer**
  - Validates SQL (allowlist + denylist + single statement)
  - Normalizes user limits (max rows, timeouts)

- **Explorer module (`src/db_explorer_mcp/explorer/`)**
  - `database_explorer.py`: domínio único do MCP selector
    - catalog exploration (`list_schemas`, `list_tables`, `describe_table`, `list_indexes`, `list_foreign_keys`)
    - selector execution (`run_select`)
    - query understanding (`explain_query`, `explain_query_intent`)
  - `catalog_queries.py`: SQL estático de introspecção em `information_schema` e `pg_catalog`

- **Schema contracts (`src/db_explorer_mcp/schemas/`)**
  - Pydantic models explícitos para request/response
  - Contrato estável para tools MCP

## High-level dataflow

```mermaid
flowchart TD
  Client[Client_LLM] -->|MCP_tool_call| FastMcpServer
  FastMcpServer --> DatabaseExplorer
  DatabaseExplorer --> SafetyLayer
  SafetyLayer -->|approved_sql| DbGateway
  DbGateway -->|read_only_tx| Postgres[(PostgresDB)]
  Postgres --> DbGateway
  DbGateway --> DatabaseExplorer
  DatabaseExplorer --> FastMcpServer
  FastMcpServer -->|typed_response| Client
```

## Current folder layout

- `src/db_explorer_mcp/server.py`
- `src/db_explorer_mcp/explorer/database_explorer.py`
- `src/db_explorer_mcp/explorer/catalog_queries.py`
- `src/db_explorer_mcp/db/gateway.py`
- `src/db_explorer_mcp/safety/sql_safety.py`
- `src/db_explorer_mcp/schemas/explorer.py`
- `src/db_explorer_mcp/schemas/query.py`

## Transport

- **Phase 1 (implemented first)**: STDIO for local clients (e.g. desktop apps).
- **Phase 2 (planned)**: HTTP/SSE, preserving the same tool contracts and safety guarantees.

## Selector guarantees

- Only read-only SQL is accepted by `SqlSafety`.
- Every execution is wrapped in `BEGIN READ ONLY`.
- Timeouts and row limits are enforced in gateway and explorer.
- The server is designed for exploration and analysis, not mutation.