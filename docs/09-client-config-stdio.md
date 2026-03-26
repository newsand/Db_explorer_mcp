# Client config example (STDIO)

This is a generic example of launching the server as a STDIO MCP process.

## Command

- Command: `uv`
- Args: `["run", "db-explorer-mcp"]`

## Environment

- `POSTGRES_DSN`: your read-only DSN

## Example

```json
{
  "mcpServers": {
    "db-explorer": {
      "command": "uv",
      "args": ["run", "db-explorer-mcp"],
      "env": {
        "POSTGRES_DSN": "postgresql://readonly_user:readonly_password@localhost:5432/mydatabase"
      }
    }
  }
}
```

