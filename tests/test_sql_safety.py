import unittest
from pathlib import Path
import sys

sys.path.append(str((Path(__file__).resolve().parents[1] / "src")))

from db_explorer_mcp.safety.sql_safety import SafeSql, SqlSafetyError, SqlSafety  # noqa: E402


class TestSqlSafety(unittest.TestCase):
    def setUp(self) -> None:
        self.safety = SqlSafety()

    def test_should_accept_select(self) -> None:
        result = self.safety.validate_readonly_sql("SELECT 1")
        self.assertIsInstance(result, SafeSql)

    def test_should_accept_with_select(self) -> None:
        result = self.safety.validate_readonly_sql("WITH q AS (SELECT 1) SELECT * FROM q")
        self.assertIsInstance(result, SafeSql)

    def test_should_accept_explain(self) -> None:
        result = self.safety.validate_readonly_sql("EXPLAIN SELECT 1")
        self.assertIsInstance(result, SafeSql)

    def test_should_reject_empty_sql(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("")

    def test_should_reject_update(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("UPDATE users SET name = 'x'")

    def test_should_reject_insert(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("INSERT INTO users(id) VALUES (1)")

    def test_should_reject_delete(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("DELETE FROM users")

    def test_should_reject_ddl_create(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("CREATE TABLE t(id int)")

    def test_should_reject_multiple_statements(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("SELECT 1; SELECT 2")

    def test_should_reject_pg_sleep(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("SELECT pg_sleep(30)")

    def test_should_reject_pg_terminate_backend(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("SELECT pg_terminate_backend(1234)")

    def test_should_reject_dblink_exec(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("SELECT dblink_exec('DROP TABLE users')")

    def test_should_reject_lo_export(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("SELECT lo_export(1, '/tmp/out.bin')")

    def test_should_reject_pg_read_file(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("SELECT pg_read_file('/etc/passwd')")

    def test_should_reject_pg_cancel_backend(self) -> None:
        with self.assertRaises(SqlSafetyError):
            self.safety.validate_readonly_sql("SELECT pg_cancel_backend(42)")


if __name__ == "__main__":
    unittest.main()
