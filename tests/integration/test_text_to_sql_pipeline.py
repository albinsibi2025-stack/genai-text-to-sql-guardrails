
from unittest.mock import MagicMock

import pytest

from src.generation.text_to_sql_pipeline import TextToSQLPipeline


@pytest.fixture
def pipeline():
    """Create a pipeline with mocked dependencies."""

    instance = TextToSQLPipeline()

    instance.sql_generator = MagicMock()
    instance.sql_validator = MagicMock()
    instance.sql_executor = MagicMock()
    instance.back_translation = MagicMock()
    instance.intent_validator = MagicMock()

    # Default SQL validation result.
    instance.sql_validator.validate.return_value = (
        True,
        "SQL validation successful.",
    )

    return instance


def test_successful_pipeline_execution(pipeline):
    """Test successful SQL generation and execution."""

    pipeline.sql_generator.generate_sql.return_value = (
        "SELECT * FROM customers WHERE city = 'New York'"
    )

    pipeline.back_translation.explain_sql.return_value = (
        "Retrieve all customers from New York."
    )

    pipeline.intent_validator.validate_intent.return_value = {
        "match": True,
        "confidence": 95,
        "reason": "The explanation matches the question.",
    }

    pipeline.sql_executor.execute.return_value = {
        "columns": ["customer_id", "name", "city"],
        "rows": [[1, "Alice Johnson", "New York"]],
        "row_count": 1,
        "truncated": False,
        "max_rows": 100,
        "success": True,
    }

    result = pipeline.run("Show all customers from New York.")

    assert result["success"] is True
    assert result["intent_validation"]["match"] is True
    assert result["intent_validation"]["confidence"] == 95
    assert result["result"]["row_count"] == 1

    pipeline.sql_validator.validate.assert_called_once()
    pipeline.back_translation.explain_sql.assert_called_once()
    pipeline.intent_validator.validate_intent.assert_called_once()
    pipeline.sql_executor.execute.assert_called_once()


def test_pipeline_rejects_intent_mismatch(pipeline):
    """Test rejection when generated SQL does not match user intent."""

    pipeline.sql_generator.generate_sql.return_value = (
        "SELECT * FROM customers WHERE city = 'Chicago'"
    )

    pipeline.back_translation.explain_sql.return_value = (
        "Retrieve customers from Chicago."
    )

    pipeline.intent_validator.validate_intent.return_value = {
        "match": False,
        "confidence": 95,
        "reason": "Requested New York but generated Chicago.",
    }

    result = pipeline.run("Show all customers from New York.")

    assert result["success"] is False
    assert result["result"] is None
    assert result["intent_validation"]["match"] is False

    pipeline.sql_executor.execute.assert_not_called()


def test_pipeline_rejects_empty_question(pipeline):
    """Test that empty questions are rejected."""

    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        pipeline.run("")

    pipeline.sql_generator.generate_sql.assert_not_called()


def test_pipeline_rejects_low_confidence(pipeline):
    """Reject intent evaluations below the confidence threshold."""

    pipeline.sql_generator.generate_sql.return_value = (
        "SELECT * FROM customers WHERE city = 'New York'"
    )

    pipeline.back_translation.explain_sql.return_value = (
        "Retrieve customers from New York."
    )

    pipeline.intent_validator.validate_intent.return_value = {
        "match": True,
        "confidence": 65,
        "reason": "The explanation mostly matches.",
    }

    result = pipeline.run("Show all customers from New York.")

    assert result["success"] is False
    assert result["result"] is None
    assert "below the required threshold" in result["message"]

    pipeline.sql_executor.execute.assert_not_called()


def test_pipeline_rejects_invalid_sql(pipeline):
    """Reject invalid SQL before back-translation."""

    pipeline.sql_generator.generate_sql.return_value = (
        "DELETE FROM customers"
    )

    pipeline.sql_validator.validate.return_value = (
        False,
        "Only SELECT queries are allowed.",
    )

    result = pipeline.run("Show all customers.")

    assert result["success"] is False
    assert result["sql_explanation"] is None
    assert "SQL rejected" in result["message"]

    pipeline.back_translation.explain_sql.assert_not_called()
    pipeline.intent_validator.validate_intent.assert_not_called()
    pipeline.sql_executor.execute.assert_not_called()


def test_pipeline_accepts_confidence_at_threshold(pipeline):
    """Accept intent confidence exactly at the minimum threshold."""

    pipeline.sql_generator.generate_sql.return_value = (
        "SELECT * FROM customers"
    )

    pipeline.back_translation.explain_sql.return_value = (
        "Retrieve all customers."
    )

    pipeline.intent_validator.validate_intent.return_value = {
        "match": True,
        "confidence": 80,
        "reason": "The explanation matches the question.",
    }

    pipeline.sql_executor.execute.return_value = {
        "columns": ["customer_id"],
        "rows": [[1]],
        "row_count": 1,
        "truncated": False,
        "max_rows": 100,
        "success": True,
    }

    result = pipeline.run("Show all customers.")

    assert result["success"] is True
    assert result["intent_validation"]["confidence"] == 80
    pipeline.sql_executor.execute.assert_called_once()


def test_pipeline_rejects_intent_mismatch_even_with_high_confidence(
    pipeline,
):
    """Reject mismatched intent even when confidence is high."""

    pipeline.sql_generator.generate_sql.return_value = (
        "SELECT * FROM customers"
    )

    pipeline.back_translation.explain_sql.return_value = (
        "Retrieve all products."
    )

    pipeline.intent_validator.validate_intent.return_value = {
        "match": False,
        "confidence": 99,
        "reason": "The explanation describes products instead.",
    }

    result = pipeline.run("Show all customers.")

    assert result["success"] is False
    assert "does not match" in result["message"]
    pipeline.sql_executor.execute.assert_not_called()


def test_pipeline_propagates_execution_errors(pipeline):
    """Propagate database execution errors."""

    pipeline.sql_generator.generate_sql.return_value = (
        "SELECT * FROM customers"
    )

    pipeline.back_translation.explain_sql.return_value = (
        "Retrieve all customers."
    )

    pipeline.intent_validator.validate_intent.return_value = {
        "match": True,
        "confidence": 95,
        "reason": "The explanation matches the question.",
    }

    pipeline.sql_executor.execute.side_effect = RuntimeError(
        "SQL execution failed"
    )

    with pytest.raises(
        RuntimeError,
        match="SQL execution failed",
    ):
        pipeline.run("Show all customers.")
