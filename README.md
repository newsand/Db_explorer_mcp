# DB Explorer MCP (Postgres, read-only)

A **read-only** MCP server built with **FastMCP** for exploring PostgreSQL databases.

Only `SELECT` / `WITH ... SELECT` / `EXPLAIN ...` are accepted. Every query runs inside a `READ ONLY` transaction with enforced timeouts. See `docs/02-security-model.md`.

---

## Modes

| Mode | When to use | Transport |
|------|-------------|-----------|
| **HTTP/SSE — remote** | Deployed on Coolify / any server | `streamable-http` |
| **HTTP/SSE — local** | Local dev, agent on same machine | `streamable-http` |
| **STDIO — local** | Local dev, agent spawns the process | `stdio` |

---

## Run: HTTP/SSE remote (deployed)

The server is deployed as a container (e.g. Coolify with Nixpacks). No local setup needed.

Required env vars on the platform:

```
POSTGRES_DSN=postgresql://user:pass@host:5432/db?sslmode=require
```

The MCP endpoint will be at `https://YOUR_DOMAIN/mcp`.

### Client config

Use `clients/http-remote.json` — replace `YOUR_DOMAIN`:

```json
{
  "mcpServers": {
    "db-explorer": {
      "transport": "streamable-http",
      "url": "https://YOUR_DOMAIN/mcp"
    }
  }
}
```

---

## Run: HTTP/SSE local

Runs the server locally as an HTTP process. The agent connects over HTTP instead of spawning a subprocess.

```bash
cd DB_Explorer_MCP
export POSTGRES_DSN='postgresql://readonly_user:readonly_password@localhost:5432/mydatabase'
uv run db-explorer-mcp
```

Server starts on `http://localhost:8000/mcp`.

### Client config

Use `clients/http-local.json`:

```json
{
  "mcpServers": {
    "db-explorer": {
      "transport": "streamable-http",
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

---

## Run: STDIO local

The agent spawns the server as a subprocess and communicates over stdin/stdout. No port needed.

```bash
export POSTGRES_DSN='postgresql://readonly_user:readonly_password@localhost:5432/mydatabase'
export STDIO_MODE=true
uv run db-explorer-mcp
```

### Client config

Use `clients/stdio-local.json` — the agent handles the process lifecycle:

```json
{
  "mcpServers": {
    "db-explorer": {
      "command": "uv",
      "args": ["run", "db-explorer-mcp"],
      "env": {
        "POSTGRES_DSN": "postgresql://readonly_user:readonly_password@localhost:5432/mydatabase",
        "STDIO_MODE": "true"
      }
    }
  }
}
```

---

## Client files

| File | Mode |
|------|------|
| `clients/http-remote.json` | HTTP/SSE deployed (Coolify) |
| `clients/http-local.json` | HTTP/SSE local |
| `clients/stdio-local.json` | STDIO local |

---

## Environment variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `POSTGRES_DSN` | Yes | — | PostgreSQL connection string |
| `STDIO_MODE` | No | `false` | Set `true` to force STDIO transport |
| `DB_EXPLORER_MCP_PORT` | No | `8000` | HTTP port |
| `DB_EXPLORER_MCP_PATH` | No | `/mcp` | HTTP path |
| `PORT` | No | — | Platform-provided port (overrides `DB_EXPLORER_MCP_PORT`) |
| `DB_EXPLORER_MAX_ROWS` | No | `500` | Max rows per query |
| `DB_EXPLORER_STATEMENT_TIMEOUT_MS` | No | `5000` | Statement timeout |
