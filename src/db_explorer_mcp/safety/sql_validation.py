from __future__ import annotations

import re


class SqlSafetyError(ValueError):
    """Raised when SQL is not allowed under read-only policy."""


FORBIDDEN_KEYWORDS = {
    "alter",
    "analyze",
    "attach",
    "begin",
    "call",
    "checkpoint",
    "cluster",
    "commit",
    "copy",
    "create",
    "deallocate",
    "delete",
    "discard",
    "do",
    "drop",
    "execute",
    "grant",
    "import",
    "insert",
    "listen",
    "load",
    "lock",
    "merge",
    "move",
    "notify",
    "prepare",
    "refresh",
    "reindex",
    "release",
    "reset",
    "revoke",
    "rollback",
    "savepoint",
    "security",
    "set",
    "show",
    "truncate",
    "unlisten",
    "update",
    "vacuum",
}


FORBIDDEN_FUNCTIONS = {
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


def validate_readonly_sql(
    p_sql: str,
    *,
    p_allow_explain: bool = True,
    p_allow_explain_analyze: bool = False,
) -> str:
    """Validate and normalize SQL for read-only execution.

    Returns a normalized SQL string that is safe to send to the DB gateway.
    Raises SqlSafetyError when the SQL is not permitted.
    """
    if not isinstance(p_sql, str) or not p_sql.strip():
        raise SqlSafetyError("sql must be a non-empty string")

    normalized_sql = _normalize_sql(p_sql)
    if ";" in normalized_sql:
        raise SqlSafetyError("multiple statements are not allowed")

    starts_with = _first_keyword(normalized_sql)
    if starts_with is None:
        raise SqlSafetyError("could not determine SQL statement type")

    if starts_with in {"select", "with"}:
        _reject_forbidden_terms(normalized_sql)
        return normalized_sql

    if starts_with == "explain":
        if not p_allow_explain:
            raise SqlSafetyError("EXPLAIN is not allowed")

        if not p_allow_explain_analyze and re.search(r"\banalyze\b", normalized_sql, flags=re.IGNORECASE):
            raise SqlSafetyError("EXPLAIN ANALYZE is not allowed")

        _reject_forbidden_terms(normalized_sql, p_allow_analyze_word=p_allow_explain_analyze)
        return normalized_sql

    raise SqlSafetyError(f"statement type '{starts_with}' is not allowed")


def _normalize_sql(p_sql: str) -> str:
    without_block_comments = re.sub(r"(?s)/\\*.*?\\*/", " ", p_sql)
    without_line_comments = re.sub(r"(?m)--.*?$", " ", without_block_comments)
    collapsed = re.sub(r"\\s+", " ", without_line_comments)
    return collapsed.strip()


def _first_keyword(p_sql: str) -> str | None:
    match = re.match(r"(?is)^\s*([a-z_]+)", p_sql)
    if not match:
        return None
    return match.group(1).lower()


def _reject_forbidden_terms(p_sql: str, *, p_allow_analyze_word: bool = False) -> None:
    lowered = p_sql.lower()

    keyword_hits = {word for word in re.findall(r"\b[a-z_]+\b", lowered) if word in FORBIDDEN_KEYWORDS}
    if p_allow_analyze_word:
        keyword_hits.discard("analyze")

    if keyword_hits:
        joined = ", ".join(sorted(keyword_hits))
        raise SqlSafetyError(f"forbidden keyword(s) detected: {joined}")

    function_hits = {name for name in FORBIDDEN_FUNCTIONS if re.search(rf"\b{name}\s*\(", lowered)}
    if function_hits:
        joined = ", ".join(sorted(function_hits))
        raise SqlSafetyError(f"forbidden function(s) detected: {joined}")

