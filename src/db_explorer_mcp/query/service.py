from __future__ import annotations

import json
from dataclasses import dataclass

import sqlparse

from db_explorer_mcp.config import AppConfig
from db_explorer_mcp.db.gateway import PostgresGateway
from db_explorer_mcp.safety.sql_safety import SqlSafety
from db_explorer_mcp.schemas.query import (
    ColumnSpec,
    ExplainQueryIntentResponse,
    ExplainQueryResponse,
    JoinInfo,
    RunSelectResponse,
)


@dataclass(frozen=True)
class QueryLimits:
    """Resolved limits for query execution."""

    max_rows: int
    timeout_ms: int


class QueryService:
    """Run and explain read-only queries with strict limits."""

    def __init__(self, p_config: AppConfig, p_db_gateway: PostgresGateway, p_sql_safety: SqlSafety) -> None:
        self._config = p_config
        self._db_gateway = p_db_gateway
        self._sql_safety = p_sql_safety

    def run_select(self, p_sql: str, p_max_rows: int, p_timeout_ms: int) -> RunSelectResponse:
        """Validate and execute a SELECT query with server-side limiting."""
        safe = self._sql_safety.validate_readonly_sql(p_sql)
        limits = self._resolve_limits(p_max_rows=p_max_rows, p_timeout_ms=p_timeout_ms)

        limited_sql = self._wrap_with_limit(safe.sql, p_limit=limits.max_rows + 1)
        result = self._db_gateway.execute_readonly_query(limited_sql, p_timeout_ms=limits.timeout_ms)

        truncated = len(result.rows) > limits.max_rows
        rows = result.rows[: limits.max_rows]

        columns = [ColumnSpec(name=column, type="unknown") for column in result.columns]
        row_values = [[row.get(column) for column in result.columns] for row in rows]

        return RunSelectResponse(
            columns=columns,
            rows=row_values,
            row_count=len(row_values),
            truncated=truncated,
        )

    def explain_query(self, p_sql: str, p_analyze: bool, p_timeout_ms: int) -> ExplainQueryResponse:
        """Explain a query using `EXPLAIN (FORMAT JSON)` and return a short summary."""
        safe = self._sql_safety.validate_readonly_sql(p_sql)
        limits = self._resolve_limits(p_max_rows=1, p_timeout_ms=p_timeout_ms)

        analyze_clause = ", ANALYZE true" if p_analyze else ""
        explain_sql = f"EXPLAIN (FORMAT JSON{analyze_clause}) {safe.sql}"
        safe_explain = self._sql_safety.validate_readonly_sql(explain_sql)
        result = self._db_gateway.execute_readonly_query(safe_explain.sql, p_timeout_ms=limits.timeout_ms)

        if not result.rows:
            return ExplainQueryResponse(plan_json=None, summary="No plan returned by Postgres.")

        first_row = result.rows[0]
        value = next(iter(first_row.values()))
        plan_json = self._coerce_plan_json(value)
        summary = self._summarize_plan(plan_json)
        return ExplainQueryResponse(plan_json=plan_json, summary=summary)

    def explain_query_intent(self, p_sql: str) -> ExplainQueryIntentResponse:
        """Extract query intent (tables, joins, filters) using lightweight heuristics."""
        safe = self._sql_safety.validate_readonly_sql(p_sql)
        statement = sqlparse.parse(safe.sql)[0]

        tables = self._extract_tables(statement)
        joins = self._extract_joins(statement)
        filters = self._extract_filters(statement)

        notes: list[str] = []
        if "limit" not in safe.sql.lower():
            notes.append("Query has no LIMIT; consider adding one for safety and performance.")
        if not tables:
            notes.append("Could not infer referenced tables; query may be complex or use subqueries.")

        return ExplainQueryIntentResponse(tables=tables, joins=joins, filters=filters, notes=notes)

    def _resolve_limits(self, *, p_max_rows: int, p_timeout_ms: int) -> QueryLimits:
        max_rows = int(p_max_rows)
        if max_rows <= 0:
            max_rows = 1
        max_rows = min(max_rows, int(self._config.max_rows))

        timeout_ms = int(p_timeout_ms)
        if timeout_ms <= 0:
            timeout_ms = int(self._config.statement_timeout_ms)
        timeout_ms = min(timeout_ms, int(self._config.max_timeout_ms))

        return QueryLimits(max_rows=max_rows, timeout_ms=timeout_ms)

    def _wrap_with_limit(self, p_sql: str, *, p_limit: int) -> str:
        lowered = p_sql.strip().lower()
        if lowered.startswith("explain"):
            return p_sql
        return f"SELECT * FROM ({p_sql}) AS _db_explorer_q LIMIT {int(p_limit)}"

    def _coerce_plan_json(self, p_value: object) -> object:
        if isinstance(p_value, (dict, list)):
            return p_value
        if p_value is None:
            return None
        if isinstance(p_value, str):
            try:
                return json.loads(p_value)
            except Exception:
                return p_value
        return p_value

    def _summarize_plan(self, p_plan_json: object) -> str:
        if isinstance(p_plan_json, list) and p_plan_json:
            first = p_plan_json[0]
            if isinstance(first, dict) and "Plan" in first and isinstance(first["Plan"], dict):
                node_type = str(first["Plan"].get("Node Type", "unknown"))
                return f"Top plan node: {node_type}"
        return "Plan returned."

    def _extract_tables(self, p_statement: sqlparse.sql.Statement) -> list[str]:
        tables: list[str] = []
        capture_next = False
        for token in p_statement.flatten():
            value = (token.value or "").strip()
            if not value:
                continue
            lowered = value.lower()
            if lowered in {"from", "join"}:
                capture_next = True
                continue
            if capture_next:
                if lowered in {"select", "where", "group", "order", "limit", "on", "inner", "left", "right"}:
                    capture_next = False
                    continue
                tables.append(value)
                capture_next = False
        return sorted({t.strip('"') for t in tables})

    def _extract_joins(self, p_statement: sqlparse.sql.Statement) -> list[JoinInfo]:
        joins: list[JoinInfo] = []
        sql = p_statement.value
        lowered = sql.lower()
        if " join " not in lowered:
            return joins
        return joins

    def _extract_filters(self, p_statement: sqlparse.sql.Statement) -> list[str]:
        lowered = p_statement.value.lower()
        if " where " not in lowered:
            return []
        parts = p_statement.value.split("WHERE", 1)
        if len(parts) != 2:
            parts = p_statement.value.split("where", 1)
        if len(parts) != 2:
            return []
        tail = parts[1].strip()
        for stop in [" group by ", " order by ", " limit ", " fetch "]:
            idx = tail.lower().find(stop)
            if idx != -1:
                tail = tail[:idx].strip()
        return [tail] if tail else []

