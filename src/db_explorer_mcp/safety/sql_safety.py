from __future__ import annotations

import re
from dataclasses import dataclass

import sqlparse


@dataclass(frozen=True)
class SafeSql:
    """A validated, single-statement SQL string."""

    sql: str


class SqlSafetyError(ValueError):
    """Raised when SQL fails read-only safety checks."""


_FORBIDDEN_FUNCTIONS = {
    "dblink_connect",
    "dblink_exec",
    "lo_export",
    "lo_import",
    "pg_advisory_lock",
    "pg_cancel_backend",
    "pg_read_file",
    "pg_sleep",
    "pg_terminate_backend",
    "pg_write_file",
}


class SqlSafety:
    """Validate SQL for read-only execution (selector mode)."""

    _denied_tokens = {
        "insert",
        "update",
        "delete",
        "merge",
        "create",
        "alter",
        "drop",
        "truncate",
        "grant",
        "revoke",
        "comment",
        "vacuum",
        "reindex",
        "copy",
        "call",
        "do",
        "execute",
        "listen",
        "notify",
        "unlisten",
        "refresh",
        "cluster",
        "checkpoint",
        "discard",
        "security",
        "reset",
        "set",
        "begin",
        "commit",
        "rollback",
        "savepoint",
        "release",
        "lock",
        "transaction",
        "prepare",
        "deallocate",
    }

    def validate_readonly_sql(self, p_sql: str) -> SafeSql:
        """Validate that the SQL is a single SELECT/EXPLAIN statement with no writes."""
        sql = (p_sql or "").strip()
        if not sql:
            raise SqlSafetyError("SQL is empty.")

        statements = [s for s in sqlparse.parse(sql) if s and s.value and s.value.strip()]
        if len(statements) != 1:
            raise SqlSafetyError("Only a single SQL statement is allowed.")

        normalized = statements[0].value.strip()
        lowered = normalized.lower()

        if ";" in lowered:
            raise SqlSafetyError("Semicolons are not allowed.")

        first_keyword = self._first_keyword(lowered)
        if first_keyword not in {"select", "with", "explain"}:
            raise SqlSafetyError("Only SELECT/CTE/EXPLAIN statements are allowed.")

        for token in self._keyword_tokens(lowered):
            if token in self._denied_tokens:
                raise SqlSafetyError(f"Denied SQL keyword: {token}")

        for fn in _FORBIDDEN_FUNCTIONS:
            if re.search(rf"\b{re.escape(fn)}\s*\(", lowered):
                raise SqlSafetyError(f"Forbidden function call: {fn}")

        return SafeSql(sql=normalized)

    def _first_keyword(self, p_lowered_sql: str) -> str | None:
        parsed = sqlparse.parse(p_lowered_sql)
        if not parsed:
            return None
        statement = parsed[0]
        for token in statement.flatten():
            value = (token.value or "").strip()
            if not value:
                continue
            if token.is_whitespace:
                continue
            return value.lower()
        return None

    def _keyword_tokens(self, p_lowered_sql: str) -> set[str]:
        parsed = sqlparse.parse(p_lowered_sql)
        if not parsed:
            return set()
        statement = parsed[0]
        tokens: set[str] = set()
        for token in statement.flatten():
            value = (token.value or "").strip()
            if not value:
                continue
            if token.is_whitespace:
                continue
            if value.isidentifier():
                tokens.add(value.lower())
        return tokens

