## DB Explorer MCP (Postgres, read-only)

This repository contains a **read-only** MCP server built with **FastMCP** for exploring PostgreSQL databases.

### Run (STDIO)

Set the DSN and start the server:

```bash
cd DB_Explorer_MCP
export POSTGRES_DSN='postgresql://readonly_user:readonly_password@localhost:5432/mydatabase'
uv run db-explorer-mcp
```

### Safety

This server is designed as a **selector**:

- only `SELECT` / `WITH ... SELECT` / `EXPLAIN ...` are accepted
- every execution runs in a **READ ONLY** transaction with timeouts

See `docs/02-security-model.md`.

