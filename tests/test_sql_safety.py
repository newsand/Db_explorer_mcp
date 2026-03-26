from __future__ import annotations

import pytest

from db_explorer_mcp.safety.sql_safety import SqlSafety, SqlSafetyError


def test_validate_readonly_sql_should_allow_select() -> None:
    safety = SqlSafety()
    safe = safety.validate_readonly_sql("SELECT 1")
    assert safe.sql.upper().startswith("SELECT")


def test_validate_readonly_sql_should_allow_cte_select() -> None:
    safety = SqlSafety()
    safe = safety.validate_readonly_sql("WITH x AS (SELECT 1) SELECT * FROM x")
    assert safe.sql.lower().startswith("with")


def test_validate_readonly_sql_should_allow_explain_select() -> None:
    safety = SqlSafety()
    safe = safety.validate_readonly_sql("EXPLAIN (FORMAT JSON) SELECT 1")
    assert safe.sql.lower().startswith("explain")


def test_validate_readonly_sql_should_reject_multiple_statements() -> None:
    safety = SqlSafety()
    with pytest.raises(SqlSafetyError):
        safety.validate_readonly_sql("SELECT 1; SELECT 2")


def test_validate_readonly_sql_should_reject_insert() -> None:
    safety = SqlSafety()
    with pytest.raises(SqlSafetyError):
        safety.validate_readonly_sql("INSERT INTO t (id) VALUES (1)")


def test_validate_readonly_sql_should_reject_update() -> None:
    safety = SqlSafety()
    with pytest.raises(SqlSafetyError):
        safety.validate_readonly_sql("UPDATE t SET id = 2")

