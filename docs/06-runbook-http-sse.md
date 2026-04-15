# Runbook (HTTP/SSE) - planned

## Goal

Provide an alternative transport to STDIO so the same tool surface can be hosted and accessed remotely.

## Requirements

- Preserve tool contracts defined in `04-mcp-tools-contracts.md`.
- Preserve read-only guarantees from `02-security-model.md`.
- Require explicit authentication (e.g. bearer token or mTLS).
- Keep DSN sourced from environment variables (never from requests).

## Suggested approach

- Keep core logic transport-agnostic:
  - db gateway
  - safety layer
  - explorer/explainer
  - schemas
- Add a transport entrypoint that exposes the same FastMCP server over HTTP/SSE.

## Proposed structure

- Keep `db_explorer_mcp/server.py` as the STDIO entrypoint.
- Add `db_explorer_mcp/http_server.py` as the HTTP/SSE entrypoint.
- Share a `create_mcp_app()` factory so tool registration is not duplicated.

## Operational notes

- Deploy behind a reverse proxy with rate limiting.
- Ensure secrets are injected via environment variables (not request payloads).
- Add request-level limits and global concurrency limits.

