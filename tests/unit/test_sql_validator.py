
import pytest

from src.guardrails.sql_validator import SQLValidator


@pytest.fixture
def validator():
    return SQLValidator()


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM customers",
        "SELECT name FROM customers WHERE city = 'New York'",
        "SELECT COUNT(*) FROM orders",
        "SELECT c.name, o.order_id FROM customers c "
        "JOIN orders o ON c.customer_id = o.customer_id",
        "SELECT * FROM products",
        "SELECT LOWER(name) FROM customers",
        "SELECT * FROM customers LIMIT 10",
        """
        WITH recent_orders AS (
            SELECT * FROM orders
        )
        SELECT * FROM recent_orders
        """,
    ],
)
def test_valid_select_queries(validator, sql):
    valid, message = validator.validate(sql)

    assert valid is True
    assert message == "SQL validation successful."


@pytest.mark.parametrize(
    "sql",
    [
        "INSERT INTO customers VALUES (9, 'Test', NULL, NULL, NULL)",
        "UPDATE customers SET city = 'London'",
        "DELETE FROM customers",
        "DROP TABLE customers",
        "ALTER TABLE customers ADD COLUMN age INTEGER",
        "CREATE TABLE test_table (id INTEGER)",
        "TRUNCATE TABLE customers",
        "SELECT * FROM customers; DROP TABLE customers",
        "SELECT * FROM unknown_table",
        "SELECT * FROM read_csv('data.csv')",
        "SELECT * FROM read_parquet('data.parquet')",
        "SELECT * FROM customers, read_csv('data.csv')",
        "SELECT * FROM customers WHERE random() > 0.5",
        "SELECT * FROM customers WHERE version() IS NOT NULL",
        "SELECT * FROM customers WHERE city IN (SELECT city FROM secret_table)",
    ],
)
def test_unsafe_queries_are_rejected(validator, sql):
    valid, message = validator.validate(sql)

    assert valid is False
    assert message


@pytest.mark.parametrize(
    "sql",
    [
        "",
        "   ",
    ],
)
def test_empty_queries_are_rejected(validator, sql):
    valid, message = validator.validate(sql)

    assert valid is False
    assert message == "SQL query cannot be empty."


def test_sql_comments_are_rejected(validator):
    sql = "SELECT * FROM customers -- internal comment"

    valid, message = validator.validate(sql)

    assert valid is False
    assert message == "SQL comments are not allowed."


def test_unknown_table_in_join_is_rejected(validator):
    sql = """
    SELECT *
    FROM customers c
    JOIN secret_table s
    ON c.customer_id = s.customer_id
    """

    valid, message = validator.validate(sql)

    assert valid is False
    assert message


def test_external_schema_is_rejected(validator):
    sql = "SELECT * FROM other_schema.customers"

    valid, message = validator.validate(sql)

    assert valid is False
    assert message

def test_union_query_with_allowed_tables(validator):
    """Allow UNION queries using approved tables."""

    sql = """
    SELECT name FROM customers
    UNION
    SELECT name FROM products
    """

    valid, message = validator.validate(sql)

    assert valid is True
    assert message == "SQL validation successful."


def test_union_query_with_unknown_table_is_rejected(validator):
    """Reject UNION queries referencing unknown tables."""

    sql = """
    SELECT name FROM customers
    UNION
    SELECT name FROM secret_table
    """

    valid, message = validator.validate(sql)

    assert valid is False
    assert message


def test_multiple_statements_with_trailing_semicolon(validator):
    """Reject multiple statements even with trailing semicolons."""

    sql = """
    SELECT * FROM customers;
    DELETE FROM customers;
    """

    valid, message = validator.validate(sql)

    assert valid is False
    assert message == "Only one SQL statement is allowed."


def test_nested_query_with_unknown_table_is_rejected(validator):
    """Reject unknown tables inside nested queries."""

    sql = """
    SELECT *
    FROM customers
    WHERE city IN (
        SELECT city FROM secret_table
    )
    """

    valid, message = validator.validate(sql)

    assert valid is False
    assert message


def test_nested_query_with_allowed_tables(validator):
    """Allow nested queries using approved tables."""

    sql = """
    SELECT *
    FROM customers
    WHERE customer_id IN (
        SELECT customer_id FROM orders
    )
    """

    valid, message = validator.validate(sql)

    assert valid is True
    assert message == "SQL validation successful."


def test_external_schema_in_join_is_rejected(validator):
    """Reject external schemas in JOIN operations."""

    sql = """
    SELECT *
    FROM customers c
    JOIN other_schema.orders o
    ON c.customer_id = o.customer_id
    """

    valid, message = validator.validate(sql)

    assert valid is False
    assert message


def test_unapproved_function_is_rejected(validator):
    """Reject functions that are not in the allowlist."""

    sql = "SELECT RANDOM() FROM customers"

    valid, message = validator.validate(sql)

    assert valid is False
    assert "function is not allowed" in message
