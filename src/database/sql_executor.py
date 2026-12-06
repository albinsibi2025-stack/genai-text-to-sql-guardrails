
from sqlalchemy import text

from src.database.connection import get_engine
from src.guardrails.sql_validator import SQLValidator


class SQLExecutor:
    """Execute validated SQL with read-only access and execution limits."""

    MAX_ROWS = 100
    DEFAULT_TIMEOUT_MS = 5000

    def __init__(
        self,
        max_rows: int = MAX_ROWS,
        timeout_ms: int = DEFAULT_TIMEOUT_MS,
    ):
        if max_rows <= 0:
            raise ValueError("Maximum rows must be greater than zero.")

        if timeout_ms <= 0:
            raise ValueError("Timeout must be greater than zero.")

        self.max_rows = max_rows
        self.timeout_ms = timeout_ms
        self.validator = SQLValidator()

    def execute(self, sql: str) -> dict:
        """Validate and execute a read-only SQL query."""

        is_valid, message = self.validator.validate(sql)

        if not is_valid:
            raise ValueError(f"SQL rejected: {message}")

        engine = get_engine()

        try:
            with engine.connect() as connection:

                # Configure DuckDB query execution timeout.
                connection.exec_driver_sql(
                    f"SET max_execution_time = {self.timeout_ms}"
                )

                result = connection.execute(text(sql))

                columns = list(result.keys())

                # Fetch one extra row to detect truncation.
                fetched_rows = result.fetchmany(self.max_rows + 1)

                truncated = len(fetched_rows) > self.max_rows
                rows = fetched_rows[:self.max_rows]

                return {
                    "columns": columns,
                    "rows": [list(row) for row in rows],
                    "row_count": len(rows),
                    "truncated": truncated,
                    "max_rows": self.max_rows,
                    "success": True,
                }

        except Exception as exc:

            if "query exceeded maximum execution time" in str(exc).lower():
                raise RuntimeError(
                    f"SQL execution timed out after {self.timeout_ms} ms."
                ) from exc

            raise RuntimeError(
                f"SQL execution failed: {exc}"
            ) from exc

        finally:
            engine.dispose()


if __name__ == "__main__":
    executor = SQLExecutor()

    query = """
        SELECT customer_id, name, city
        FROM customers
        WHERE city = 'New York'
    """

    result = executor.execute(query)

    print("QUERY RESULTS")
    print("=============")
    print("Columns:", result["columns"])
    print("Rows:", result["rows"])
    print("Returned rows:", result["row_count"])
    print("Truncated:", result["truncated"])
    print("Maximum rows:", result["max_rows"])
    print("Success:", result["success"])
