from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import psycopg
from psycopg import rows

from db_explorer_mcp.config import AppConfig


@dataclass(frozen=True, slots=True)
class QueryResult:
    """Result of a read-only query execution."""

    columns: list[str]
    rows: list[dict[str, Any]]


class PostgresGateway:
    """Execute Postgres queries in a read-only and time-bounded manner."""

    def __init__(self, p_config: AppConfig) -> None:
        self._config = p_config

    def execute_readonly_query(
        self,
        p_sql: str,
        p_parameters: Sequence[Any] | Mapping[str, Any] | None = None,
        *,
        p_timeout_ms: int | None = None,
    ) -> QueryResult:
        """Execute a single statement inside a READ ONLY transaction.

        The caller must provide SQL already validated by the safety layer.
        """
        timeout_ms = self._resolve_timeout_ms(p_timeout_ms)

        with psycopg.connect(self._config.postgres_dsn, row_factory=rows.dict_row) as connection:
            try:
                self._begin_readonly_transaction(connection, p_timeout_ms=timeout_ms)
                cursor = connection.execute(p_sql, p_parameters)
                result_rows = cursor.fetchall()
                columns = [description.name for description in cursor.description] if cursor.description else []
                return QueryResult(columns=columns, rows=[dict(row) for row in result_rows])
            finally:
                connection.rollback()

    def _begin_readonly_transaction(self, p_connection: psycopg.Connection[Any], *, p_timeout_ms: int) -> None:
        p_connection.execute("BEGIN READ ONLY")
        p_connection.execute("SET LOCAL statement_timeout = %s", (p_timeout_ms,))
        p_connection.execute("SET LOCAL lock_timeout = %s", (self._config.lock_timeout_ms,))
        p_connection.execute(
            "SET LOCAL idle_in_transaction_session_timeout = %s",
            (self._config.idle_in_transaction_session_timeout_ms,),
        )

    def _resolve_timeout_ms(self, p_timeout_ms: int | None) -> int:
        if p_timeout_ms is None:
            return self._config.statement_timeout_ms

        if p_timeout_ms <= 0:
            raise ValueError("timeout must be a positive integer (ms)")

        return min(p_timeout_ms, self._config.max_timeout_ms)
