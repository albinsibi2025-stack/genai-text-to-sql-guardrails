
from unittest.mock import MagicMock, patch

import pytest

from src.database.sql_executor import SQLExecutor


@pytest.fixture
def executor():
    return SQLExecutor(max_rows=2)


@patch("src.database.sql_executor.get_engine")
def test_execute_returns_rows(mock_get_engine, executor):
    engine = MagicMock()
    connection = MagicMock()
    result = MagicMock()

    mock_get_engine.return_value = engine
    engine.connect.return_value.__enter__.return_value = connection
    connection.execute.return_value = result

    result.keys.return_value = ["customer_id", "name"]
    result.fetchmany.return_value = [
        (1, "Alice"),
        (2, "Bob"),
    ]

    response = executor.execute("SELECT * FROM customers")

    assert response["success"] is True
    assert response["row_count"] == 2
    assert response["truncated"] is False
    assert len(response["rows"]) == 2

    connection.exec_driver_sql.assert_called_once_with(
        "SET max_execution_time = 5000"
    )

    engine.dispose.assert_called_once()


@patch("src.database.sql_executor.get_engine")
def test_execute_detects_truncated_results(mock_get_engine, executor):
    engine = MagicMock()
    connection = MagicMock()
    result = MagicMock()

    mock_get_engine.return_value = engine
    engine.connect.return_value.__enter__.return_value = connection
    connection.execute.return_value = result

    result.keys.return_value = ["customer_id"]
    result.fetchmany.return_value = [
        (1,),
        (2,),
        (3,),
    ]

    response = executor.execute("SELECT customer_id FROM customers")

    assert response["row_count"] == 2
    assert response["truncated"] is True
    assert len(response["rows"]) == 2


def test_execute_rejects_invalid_sql(executor):
    with pytest.raises(ValueError, match="SQL rejected"):
        executor.execute("DELETE FROM customers")


def test_max_rows_must_be_positive():
    with pytest.raises(ValueError):
        SQLExecutor(max_rows=0)


def test_default_timeout():
    executor = SQLExecutor()

    assert executor.timeout_ms == 5000


def test_custom_timeout():
    executor = SQLExecutor(timeout_ms=3000)

    assert executor.timeout_ms == 3000


@pytest.mark.parametrize("timeout", [0, -1, -5000])
def test_timeout_must_be_positive(timeout):
    with pytest.raises(ValueError, match="Timeout must be greater than zero"):
        SQLExecutor(timeout_ms=timeout)


@patch("src.database.sql_executor.get_engine")
def test_custom_timeout_is_applied(mock_get_engine):
    executor = SQLExecutor(timeout_ms=3000)

    engine = MagicMock()
    connection = MagicMock()
    result = MagicMock()

    mock_get_engine.return_value = engine
    engine.connect.return_value.__enter__.return_value = connection
    connection.execute.return_value = result

    result.keys.return_value = ["customer_id"]
    result.fetchmany.return_value = [(1,)]

    executor.execute("SELECT customer_id FROM customers")

    connection.exec_driver_sql.assert_called_once_with(
        "SET max_execution_time = 3000"
    )


@patch("src.database.sql_executor.get_engine")
def test_query_timeout_error(mock_get_engine, executor):
    engine = MagicMock()
    connection = MagicMock()

    mock_get_engine.return_value = engine
    engine.connect.return_value.__enter__.return_value = connection

    connection.execute.side_effect = Exception(
        "Query exceeded maximum execution time"
    )

    with pytest.raises(
        RuntimeError,
        match="SQL execution timed out after 5000 ms",
    ):
        executor.execute("SELECT * FROM customers")

    engine.dispose.assert_called_once()
