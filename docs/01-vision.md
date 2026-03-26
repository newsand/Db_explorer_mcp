# Vision

## What this is

DB Explorer MCP is a **read-only** Model Context Protocol server for **PostgreSQL**. It exposes safe tools to:

- Explore database structure (schemas, tables, columns, indexes, foreign keys)
- Run **read-only** queries (SELECT/CTE) with strict limits
- Explain queries via `EXPLAIN (FORMAT JSON)` and summarize intent
- A general only SELECT SQL endpoint

## What this is not

- A CRUD assistant
- A migration tool
- A general SQL execution endpoint
- A privileged admin tool

## Non-negotiable constraint (selector)

The server **must never** perform any write or schema-changing operation:

- No `INSERT`, `UPDATE`, `DELETE`, `MERGE`
- No `CREATE`, `ALTER`, `DROP`, `TRUNCATE`
- No `COPY ... FROM/TO`, `VACUUM`, `ANALYZE`, `REINDEX`
- No extension/user/role management

This must be enforced with **defense in depth** (validation + read-only transaction + recommended DB role).

## Primary user stories

- As a user, I can list schemas and tables to understand what exists.
- As a user, I can describe a table to see columns, types, and constraints.
- As a user, I can run a SELECT with limits and get typed results back, for exploration
- As a user, I can run a SELECT without limits and get typed results back, for final results
- As a user, I can ask the MCP to explain what a query does and how it will execute.

