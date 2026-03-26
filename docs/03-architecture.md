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

- **Explorer**
  - Uses `information_schema` and `pg_catalog` for:
    - schemas
    - tables/views
    - columns
    - indexes
    - foreign keys

- **Explainer**
  - Uses `EXPLAIN (FORMAT JSON)` to get plan data
  - Extracts and summarizes intent and key operators

- **Selector**
  - Uses `SELECT` to get plan data
  - Can execute any select.
  - Limit the size of returning.
  - Unlimited queryes must have a pagination size to prevent unexpected long requests.

## High-level dataflow

```mermaid
flowchart TD
  Client[Client_LLM] -->|MCP_tool_call| FastMcpServer
  FastMcpServer --> SafetyLayer
  SafetyLayer -->|approved_sql| DbGateway
  DbGateway -->|read_only_tx| Postgres[(PostgresDB)]
  Postgres --> DbGateway
  DbGateway --> FastMcpServer
  FastMcpServer -->|typed_response| Client
```

## Transport

- **Phase 1 (implemented first)**: STDIO for local clients (e.g. desktop apps).
- **Phase 2 (planned)**: HTTP/SSE, preserving the same tool contracts and safety guarantees.

