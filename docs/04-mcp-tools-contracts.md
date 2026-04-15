# MCP tools and contracts

This document defines the **public tool surface** exposed by the server. Each tool will be implemented with explicit **Pydantic request/response models** (no raw `dict`).

## Conventions

- All parameters use `snake_case` and are prefixed with `p_` when passed into functions.
- Errors are returned in a stable, typed shape.
- All tools must preserve the read-only guarantees described in `02-security-model.md`.

## Common types

### Error shape

- `error_code`: short, stable identifier
- `message`: user-facing description
- `details`: optional structured details safe to show

## Tools

### `list_schemas`

**Purpose**: list visible schemas.

**Request**: no parameters.

**Response**:

- `schemas`: list of schema names

### `list_tables`

**Purpose**: list tables in a schema.

**Request**:

- `p_schema`: schema name
- `p_include_views`: include views/materialized views

**Response**:

- `items`: list of `{ schema, name, kind }` where kind is `table|view|materialized_view`

### `describe_table`

**Purpose**: describe columns and key constraints.

**Request**:

- `p_schema`
- `p_table`

**Response**:

- `columns`: list of `{ name, data_type, is_nullable, default, ordinal_position }`
- `primary_key`: list of column names
- `foreign_keys`: list of `{ constraint_name, columns, referenced_schema, referenced_table, referenced_columns }`

### `list_indexes`

**Purpose**: list indexes for a table.

**Request**:

- `p_schema`
- `p_table`

**Response**:

- `indexes`: list of `{ name, is_unique, is_primary, definition }`

### `list_foreign_keys`

**Purpose**: list foreign keys for a table (shortcut of the FK section in `describe_table`).

**Request**:

- `p_schema`
- `p_table`

**Response**:

- `foreign_keys`: same shape as above

### `run_select`

**Purpose**: execute a read-only query and return a limited result set.

**Request**:

- `p_sql`: SQL string (must be SELECT/CTE; single statement)
- `p_max_rows`: maximum rows to return (bounded by server max)
- `p_timeout_ms`: statement timeout in milliseconds (bounded by server max)

**Response**:

- `columns`: list of `{ name, type }`
- `rows`: list of rows (each row is a list aligned with columns)
- `row_count`: number of returned rows
- `truncated`: whether server truncated due to limits

### `explain_query`

**Purpose**: explain a query plan using `EXPLAIN (FORMAT JSON)`.

**Request**:

- `p_sql`: SQL string (SELECT/CTE only)
- `p_analyze`: default `false` (when `true`, may be slow)
- `p_timeout_ms`

**Response**:

- `plan_json`: the raw JSON plan object
- `summary`: short extracted summary (top operators, estimated rows, key joins)

### `explain_query_intent`

**Purpose**: extract intent from a SQL query (heuristics + catalog + optional explain).

**Request**:

- `p_sql`

**Response**:

- `tables`: list of `{ schema, name }` referenced
- `joins`: list of `{ left, right, join_type, condition }` when inferable
- `filters`: list of filter expressions when inferable
- `notes`: list of recommendations (indexes, limits, ambiguity)

