
from src.database.schema_inspector import SchemaInspector
from src.generation.ollama_client import OllamaClient
from src.generation.prompt_builder import SQLPromptBuilder


class SQLGenerator:
    """Generate SQL from natural-language questions."""

    def __init__(self):
        self.schema_inspector = SchemaInspector()
        self.prompt_builder = SQLPromptBuilder()
        self.llm = OllamaClient()

    def generate_sql(self, question: str) -> str:
        """Generate SQL using the actual database schema."""

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        try:
            schema = self.schema_inspector.get_full_schema()

            prompt = self.prompt_builder.build_prompt(
                question=question,
                schema=schema,
            )

            sql_query = self.llm.generate(prompt)

            return sql_query.strip()

        finally:
            self.schema_inspector.close()


if __name__ == "__main__":
    generator = SQLGenerator()

    question = "Show all customers from New York."

    print("USER QUESTION")
    print("=============")
    print(question)

    sql = generator.generate_sql(question)

    print("\nGENERATED SQL")
    print("=============")
    print(sql)
