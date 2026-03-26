# Security model (read-only)

## Threat model

The primary risk is executing SQL that causes side effects:

- Data mutation (DML)
- Schema changes (DDL)
- Resource abuse (long-running queries, large result sets)
- Sensitive data exfiltration (beyond intended scope)

## Defense in depth

### 1) SQL validation

All incoming SQL must be validated by a safety layer that:

- Allows only a small set of statement types (SELECT / WITH … SELECT / EXPLAIN …)
- Rejects known dangerous keywords and functions
- Rejects multiple statements (no `;` chaining)
- Rejects transaction control outside of server control

### 2) Read-only transaction enforcement

Every query execution must run inside a server-controlled read-only transaction:

- `BEGIN READ ONLY`
- `SET LOCAL statement_timeout = ...`
- `SET LOCAL lock_timeout = ...`
- `SET LOCAL idle_in_transaction_session_timeout = ...`

If validation fails, execution must not be attempted.

### 3) Output limits

To prevent accidental large reads:

- Default and max `p_max_rows`
- Hard cap on payload size (truncate rows/fields if needed)
- Prefer server-side `LIMIT` (wrap when necessary)

### 4) DB role recommendation

The DSN should use a dedicated Postgres role that has only:

- `CONNECT` to the database
- `USAGE` on allowed schemas
- `SELECT` on tables/views

No ownership, no DDL privileges, no function creation, no role grants.

## Logging and secrets

- DSN must be read from environment variables.
- Logs must never include full DSN with passwords.

