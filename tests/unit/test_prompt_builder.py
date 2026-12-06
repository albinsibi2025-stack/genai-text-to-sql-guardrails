
from src.generation.prompt_builder import SQLPromptBuilder


def test_prompt_contains_database_schema():
    builder = SQLPromptBuilder()

    schema = {
        "customers": [
            {
                "name": "customer_id",
                "type": "INTEGER",
                "primary_key": True,
            },
            {
                "name": "city",
                "type": "VARCHAR",
                "primary_key": False,
            },
        ]
    }

    prompt = builder.build_prompt(
        "Show customers from New York",
        schema,
    )

    assert "customers" in prompt
    assert "customer_id" in prompt
    assert "city" in prompt
    assert "New York" in prompt
    assert "SELECT" in prompt


def test_prompt_rejects_empty_question():
    builder = SQLPromptBuilder()

    try:
        builder.build_prompt("", {})
        assert False, "Expected ValueError"
    except ValueError:
        assert True
