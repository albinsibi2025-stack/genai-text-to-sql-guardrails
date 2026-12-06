
import sqlparse
import sqlglot
from sqlglot import exp
from sqlparse import tokens


class SQLValidator:
    """Validate read-only SQL using SQLGlot."""

    ALLOWED_TABLES = {
        "customers",
        "products",
        "orders",
        "order_items",
    }

    # Conservative allowlist of common, read-only SQL functions.
    ALLOWED_FUNCTIONS = {
        "COUNT",
        "SUM",
        "AVG",
        "MIN",
        "MAX",
        "LOWER",
        "UPPER",
        "LENGTH",
        "TRIM",
        "LTRIM",
        "RTRIM",
        "COALESCE",
        "NULLIF",
        "ABS",
        "ROUND",
        "CEIL",
        "CEILING",
        "FLOOR",
        "GREATEST",
        "LEAST",
        "CONCAT",
        "SUBSTRING",
        "SUBSTR",
        "REPLACE",
        "DATE_TRUNC",
        "DATE_PART",
        "EXTRACT",
        "YEAR",
        "MONTH",
        "DAY",
    }

    def validate(self, sql: str) -> tuple[bool, str]:
        """Validate one read-only SELECT query."""

        if not sql or not sql.strip():
            return False, "SQL query cannot be empty."

        # Check that exactly one statement was supplied.
        statements = [
            statement
            for statement in sqlparse.parse(sql)
            if str(statement).strip()
        ]

        if len(statements) != 1:
            return False, "Only one SQL statement is allowed."

        # Reject SQL comments.
        for token in statements[0].flatten():
            if token.ttype in tokens.Comment:
                return False, "SQL comments are not allowed."

        # Parse using DuckDB SQL syntax.
        try:
            parsed = sqlglot.parse(sql, read="duckdb")
        except sqlglot.errors.ParseError:
            return False, "Invalid SQL syntax."

        if len(parsed) != 1 or parsed[0] is None:
            return False, "Only one SQL statement is allowed."

        tree = parsed[0]

                # Only SELECT statements and SELECT-based set operations are accepted.
        if not isinstance(tree, (exp.Select, exp.SetOperation)):
            return False, "Only SELECT queries are allowed."

        # Collect CTE names so they can be used as query sources.
        cte_names = {
            cte.alias_or_name.lower()
            for cte in tree.find_all(exp.CTE)
        }

        # Validate every referenced table.
        for table in tree.find_all(exp.Table):
            table_name = table.name.lower()

            if (
                not table_name
                or table_name not in self.ALLOWED_TABLES
                and table_name not in cte_names
            ):
                return False, (
                    f"Table or data source is not allowed: "
                    f"{table_name or 'unknown'}"
                )

            # Only the main DuckDB schema is permitted.
            if table.db and table.db.lower() != "main":
                return False, "Only the main database schema is allowed."

            if table.catalog:
                return False, "External database catalogs are not allowed."

        # Reject functions outside the safe allowlist.
        for function in tree.find_all(exp.Func):
            if isinstance(function, exp.Anonymous):
                function_name = function.name.upper()
            else:
                function_name = function.sql_name().upper()

            if function_name not in self.ALLOWED_FUNCTIONS:
                return False, (
                    f"SQL function is not allowed: {function_name}"
                )

        return True, "SQL validation successful."


if __name__ == "__main__":
    validator = SQLValidator()

    test_queries = [
        "SELECT * FROM customers",
        "SELECT * FROM products",
        "SELECT COUNT(*) FROM customers",
        "SELECT * FROM customers WHERE city = 'New York'",
        "SELECT * FROM read_csv('data.csv')",
        "SELECT * FROM unknown_table",
        "DELETE FROM customers",
        "DROP TABLE customers",
        "SELECT * FROM customers; DROP TABLE customers",
        "SELECT * FROM customers -- comment",
    ]

    for query in test_queries:
        valid, message = validator.validate(query)

        print(f"\nSQL: {query}")
        print(f"Valid: {valid}")
        print(f"Message: {message}")
