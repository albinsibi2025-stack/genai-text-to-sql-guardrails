
from src.generation.sql_generator import SQLGenerator
from src.database.sql_executor import SQLExecutor
from src.guardrails.sql_validator import SQLValidator
from src.validation.back_translation import BackTranslationValidator
from src.validation.intent_validator import IntentValidator


class TextToSQLPipeline:
    """Complete guarded natural-language to SQL pipeline."""

    MIN_CONFIDENCE = 80

    def __init__(self):
        self.sql_generator = SQLGenerator()
        self.sql_validator = SQLValidator()
        self.sql_executor = SQLExecutor()
        self.back_translation = BackTranslationValidator()
        self.intent_validator = IntentValidator()

    def run(self, question: str) -> dict:
        """Generate, validate intent and execute SQL."""

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Generate SQL.
        sql_query = self.sql_generator.generate_sql(question)

        # Step 2: Validate SQL before further processing.
        is_valid, validation_message = (
            self.sql_validator.validate(sql_query)
        )

        if not is_valid:
            return {
                "question": question,
                "generated_sql": sql_query,
                "sql_explanation": None,
                "intent_validation": None,
                "result": None,
                "success": False,
                "message": f"SQL rejected: {validation_message}",
            }

        # Step 3: Explain the generated SQL.
        explanation = self.back_translation.explain_sql(
            sql_query
        )

        # Step 4: Validate whether SQL preserves user intent.
        intent_result = self.intent_validator.validate_intent(
            question=question,
            sql_explanation=explanation,
        )

        confidence = intent_result.get("confidence", 0)

        # Step 5: Reject mismatched or low-confidence SQL.
        if (
            not intent_result.get("match", False)
            or confidence < self.MIN_CONFIDENCE
        ):
            if not intent_result.get("match", False):
                rejection_message = (
                    "SQL rejected because it does not "
                    "match the user's intended request."
                )
            else:
                rejection_message = (
                    "SQL rejected because intent validation "
                    f"confidence ({confidence}) is below "
                    f"the required threshold "
                    f"({self.MIN_CONFIDENCE})."
                )

            return {
                "question": question,
                "generated_sql": sql_query,
                "sql_explanation": explanation,
                "intent_validation": intent_result,
                "result": None,
                "success": False,
                "message": rejection_message,
            }

        # Step 6: Execute validated SQL.
        # SQLExecutor performs validation again before execution.
        execution_result = self.sql_executor.execute(
            sql_query
        )

        return {
            "question": question,
            "generated_sql": sql_query,
            "sql_explanation": explanation,
            "intent_validation": intent_result,
            "result": execution_result,
            "success": True,
            "message": "Query executed successfully.",
        }


if __name__ == "__main__":
    pipeline = TextToSQLPipeline()

    question = "Show all customers from New York."

    response = pipeline.run(question)

    print("\nUSER QUESTION")
    print("=============")
    print(response["question"])

    print("\nGENERATED SQL")
    print("=============")
    print(response["generated_sql"])

    print("\nSQL EXPLANATION")
    print("===============")
    print(response["sql_explanation"])

    print("\nINTENT VALIDATION")
    print("=================")
    print(response["intent_validation"])

    print("\nQUERY RESULTS")
    print("=============")
    print(response["result"])

    print("\nPIPELINE SUCCESS:", response["success"])
    print("MESSAGE:", response["message"])
