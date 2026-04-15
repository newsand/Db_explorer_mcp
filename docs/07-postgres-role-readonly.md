# Postgres read-only role

This is a recommended setup to ensure the DSN user cannot write even if application logic fails.

## Example SQL

```sql
CREATE ROLE db_explorer_readonly LOGIN PASSWORD 'change_me';

GRANT CONNECT ON DATABASE mydatabase TO db_explorer_readonly;

GRANT USAGE ON SCHEMA public TO db_explorer_readonly;

GRANT SELECT ON ALL TABLES IN SCHEMA public TO db_explorer_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO db_explorer_readonly;
```

## Notes

- Repeat the schema grants for each schema you want the MCP to access.
- Prefer a dedicated role per environment (dev/staging/prod).

