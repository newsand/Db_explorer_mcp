import unittest
from pathlib import Path
import sys

sys.path.append(str((Path(__file__).resolve().parents[1] / "src")))

from db_explorer_mcp.safety.sql_validation import SqlSafetyError, validate_readonly_sql  # noqa: E402


class TestValidateReadonlySql(unittest.TestCase):
    def test_validate_readonly_sql_should_accept_select(self) -> None:
        normalized = validate_readonly_sql("SELECT 1")
        self.assertEqual(normalized.lower(), "select 1")

    def test_validate_readonly_sql_should_accept_with_select(self) -> None:
        normalized = validate_readonly_sql("WITH q AS (SELECT 1) SELECT * FROM q")
        self.assertTrue(normalized.lower().startswith("with q as"))

    def test_validate_readonly_sql_should_reject_update(self) -> None:
        with self.assertRaises(SqlSafetyError):
            validate_readonly_sql("UPDATE users SET name = 'x'")

    def test_validate_readonly_sql_should_reject_insert(self) -> None:
        with self.assertRaises(SqlSafetyError):
            validate_readonly_sql("INSERT INTO users(id) VALUES (1)")

    def test_validate_readonly_sql_should_reject_ddl(self) -> None:
        with self.assertRaises(SqlSafetyError):
            validate_readonly_sql("CREATE TABLE t(id int)")

    def test_validate_readonly_sql_should_reject_multiple_statements(self) -> None:
        with self.assertRaises(SqlSafetyError):
            validate_readonly_sql("SELECT 1; SELECT 2")

    def test_validate_readonly_sql_should_accept_explain(self) -> None:
        normalized = validate_readonly_sql("EXPLAIN (FORMAT JSON) SELECT 1")
        self.assertTrue(normalized.lower().startswith("explain"))

    def test_validate_readonly_sql_should_reject_explain_analyze_by_default(self) -> None:
        with self.assertRaises(SqlSafetyError):
            validate_readonly_sql("EXPLAIN (ANALYZE, FORMAT JSON) SELECT 1")

    def test_validate_readonly_sql_should_accept_explain_analyze_when_enabled(self) -> None:
        normalized = validate_readonly_sql(
            "EXPLAIN (ANALYZE, FORMAT JSON) SELECT 1",
            p_allow_explain_analyze=True,
        )
        self.assertIn("analyze", normalized.lower())

    def test_validate_readonly_sql_should_reject_pg_sleep(self) -> None:
        with self.assertRaises(SqlSafetyError):
            validate_readonly_sql("SELECT pg_sleep(1)")


if __name__ == "__main__":
    unittest.main()

