# Testing strategy

## Goals

- Prove the server enforces read-only behavior.
- Prove SQL validation rejects writes and multi-statement input.
- Ensure explorer tools return stable typed responses.

## Unit tests

- Safety layer:
  - allows `SELECT ...`
  - allows `WITH ... SELECT ...`
  - allows `EXPLAIN (FORMAT JSON) SELECT ...`
  - rejects DDL/DML keywords
  - rejects multiple statements (`;`)

## Integration tests

- Run Postgres in a container (local CI/dev).
- Use a seeded schema with:
  - at least one table
  - a foreign key
  - an index
- Verify:
  - list/describe tools return expected metadata
  - `run_select` returns limited rows
  - `explain_query` returns JSON plan
  - attempting `INSERT` is rejected before execution

