# Runbook (local / STDIO)

## Overview

This server is designed to be launched as a **local STDIO** process by an MCP-capable client.

## Environment variables

- `POSTGRES_DSN` (required): PostgreSQL DSN, for example:
  - `postgresql://readonly_user:readonly_password@localhost:5432/mydatabase`

Recommended optional variables:

- `DB_EXPLORER_MAX_ROWS` (defaulted by server)
- `DB_EXPLORER_STATEMENT_TIMEOUT_MS` (defaulted by server)
- `DB_EXPLORER_LOCK_TIMEOUT_MS` (defaulted by server)

## Running

Example (direct):

```bash
export POSTGRES_DSN='postgresql://readonly_user:readonly_password@localhost:5432/mydatabase'
uv run python -m db_explorer_mcp
```

## Troubleshooting

- If you get connection errors:
  - confirm host/port/user/password
  - confirm the role has `CONNECT` privilege
- If a query times out:
  - reduce requested `p_timeout_ms`
  - add a `LIMIT`

