"""Unit tests for Arcade A8 read-only SQL allow-list guardrails."""

import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from sql_guardrails import SQLGuardrailError, validate_readonly_sql  # noqa: E402


class TestSQLGuardrails(unittest.TestCase):
    def test_valid_select_queries(self) -> None:
        q1 = "SELECT TOP (10) CustomerKey, FirstName FROM DimCustomer ORDER BY CustomerKey;"
        self.assertEqual(
            validate_readonly_sql(q1),
            "SELECT TOP (10) CustomerKey, FirstName FROM DimCustomer ORDER BY CustomerKey",
        )

        q2 = """
        WITH RegionalSales AS (
            SELECT SalesTerritoryKey, SUM(SalesAmount) AS TotalSales
            FROM FactInternetSales
            GROUP BY SalesTerritoryKey
        )
        SELECT SalesTerritoryKey, TotalSales FROM RegionalSales ORDER BY TotalSales DESC
        """
        self.assertTrue(validate_readonly_sql(q2).startswith("WITH RegionalSales"))

    def test_string_literal_containing_keywords_is_allowed(self) -> None:
        q = "SELECT Name FROM DimProduct WHERE Name = 'DROP TABLE -- safe'"
        self.assertEqual(validate_readonly_sql(q), q)

    def test_rejects_dml_ddl_and_exec(self) -> None:
        bad_queries = [
            "DROP TABLE DimCustomer",
            "DELETE FROM FactInternetSales WHERE SalesOrderNumber = 'SO1'",
            "UPDATE DimCustomer SET EmailAddress = 'x@y.com'",
            "INSERT INTO DimCustomer (FirstName) VALUES ('Alice')",
            "EXEC sp_who2",
            "SELECT * INTO TempCopy FROM DimCustomer",
            "WITH cte AS (SELECT 1 AS n) DELETE FROM DimCustomer",
        ]
        for query in bad_queries:
            with self.subTest(query=query):
                with self.assertRaises(SQLGuardrailError):
                    validate_readonly_sql(query)

    def test_rejects_stacked_statements_and_comments(self) -> None:
        bad_queries = [
            "SELECT 1; DROP TABLE DimCustomer;",
            "SELECT * FROM DimCustomer -- bypass",
            "SELECT /* inline */ * FROM DimCustomer",
            "",
            "   ;  ",
        ]
        for query in bad_queries:
            with self.subTest(query=query):
                with self.assertRaises(SQLGuardrailError):
                    validate_readonly_sql(query)


if __name__ == "__main__":
    unittest.main()
