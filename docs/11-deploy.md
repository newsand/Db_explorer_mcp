# Deploy with Nixpacks on Coolify

## Goal

Deploy `DB Explorer MCP` as an HTTP/SSE service using Nixpacks with a reproducible build and runtime checks before real production rollout.

## Files used for deploy

- `nixpacks.toml` (root): build and start configuration
- `src/db_explorer_mcp/server.py`: runtime entrypoint (`run_http_server()`)
- `.env` / Coolify env vars: runtime configuration

## Required environment variables

- `POSTGRES_DSN` (required)
- `DB_EXPLORER_MCP_TRANSPORT` (default: `streamable-http`)
- `DB_EXPLORER_MCP_HOST` (default: `0.0.0.0`)
- `DB_EXPLORER_MCP_PORT` (default: `8000`)
- `DB_EXPLORER_MCP_PATH` (default: `/mcp`)
- `PORT` (provided by platform; takes precedence when present)

## Local validation flow (full)

Run in project root:

```bash
nixpacks detect .
nixpacks plan .
nixpacks build . --name db-explorer-mcp:local
```

Run the built image locally:

```bash
docker run --rm -p 8000:8000 \
  -e POSTGRES_DSN="$POSTGRES_DSN" \
  -e DB_EXPLORER_MCP_TRANSPORT=streamable-http \
  -e DB_EXPLORER_MCP_HOST=0.0.0.0 \
  -e DB_EXPLORER_MCP_PORT=8000 \
  -e DB_EXPLORER_MCP_PATH=/mcp \
  db-explorer-mcp:local
```

Smoke checks:

```bash
curl -i "http://localhost:8000/mcp"
```

Then run one real MCP tool call from your client against the deployed endpoint.

## Coolify configuration

1. Source: repository root `DB_Explorer_MCP`
2. Build pack: Nixpacks
3. Exposed port: `8000` (or platform dynamic `PORT`)
4. Healthcheck path: `/mcp`
5. Set environment variables:
   - `POSTGRES_DSN`
   - `DB_EXPLORER_MCP_TRANSPORT=streamable-http`
   - `DB_EXPLORER_MCP_HOST=0.0.0.0`
   - `DB_EXPLORER_MCP_PORT=8000`
   - `DB_EXPLORER_MCP_PATH=/mcp`

## Troubleshooting

### Boot fails with missing DSN

- Symptom: `POSTGRES_DSN Field required`
- Fix: add `POSTGRES_DSN` in Coolify env vars.

### Service starts but endpoint not reachable

- Confirm exposed port matches runtime port.
- Confirm path is `/mcp`.
- Confirm bind host is `0.0.0.0`.

### Build fails on dependency install

- Confirm `uv.lock` exists and is committed.
- Re-run `uv sync` locally and regenerate lock if needed.

### MCP tools timeout

- Increase `DB_EXPLORER_MAX_TIMEOUT_MS` and/or query-specific timeout.
- Validate database connectivity and network latency from runtime environment.
