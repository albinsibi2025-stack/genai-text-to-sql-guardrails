
from src.generation.ollama_client import OllamaClient


class BackTranslationValidator:
    """Explain generated SQL in natural language."""

    def __init__(self):
        self.llm = OllamaClient()

    def explain_sql(self, sql: str) -> str:
        """Translate SQL into a plain-English explanation."""

        if not sql.strip():
            raise ValueError("SQL query cannot be empty.")

        prompt = f"""
You are a SQL explanation assistant.

Explain what the following SQL query does
in simple natural language.

Do not generate SQL.
Do not execute the query.
Describe the tables, selected information,
filters, and joins where applicable.

SQL QUERY:
{sql}

EXPLANATION:
"""

        return self.llm.generate_text(prompt)


if __name__ == "__main__":
    validator = BackTranslationValidator()

    query = """
    SELECT *
    FROM customers
    WHERE city = 'New York'
    """

    explanation = validator.explain_sql(query)

    print("GENERATED SQL")
    print("=============")
    print(query)

    print("\nBACK-TRANSLATION")
    print("================")
    print(explanation)
