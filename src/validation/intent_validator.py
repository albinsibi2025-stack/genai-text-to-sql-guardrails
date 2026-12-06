
import re

from src.generation.ollama_client import OllamaClient


class IntentValidator:
    """Compare user intent with the SQL explanation."""

    def __init__(self):
        self.llm = OllamaClient()

    def validate_intent(
        self,
        question: str,
        sql_explanation: str,
    ) -> dict:
        """Evaluate semantic consistency between question and SQL."""

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not sql_explanation or not sql_explanation.strip():
            raise ValueError("SQL explanation cannot be empty.")

        prompt = f"""
You are a semantic evaluator for a Text-to-SQL system.

Determine whether the SQL explanation accurately answers
the user's original question.


EVALUATION PRINCIPLES:

1. Evaluate semantic equivalence, not exact wording.

2. The explanation does not need to repeat the user's
   question word-for-word.

3. Equivalent descriptions must be treated as equivalent.

4. A query that retrieves customer names and order IDs
   through a valid customer-order relationship satisfies
   a request for customer names and their order IDs.

5. When a query joins related tables using their correct
   relationship, understand the selected columns together.

6. Do not reject an explanation merely because it does
   not explicitly repeat words such as "each", "every",
   or "for each", if the relationship is clearly conveyed.

7. Verify all requested filters and their values.

8. Verify requested sorting, grouping, aggregation,
   and limits when present.

9. Missing or contradictory requirements mean NO.

10. Do not invent requirements that the user did not state.

IMPORTANT EXAMPLES:

Question:
Count all customers.

Explanation:
This query counts the total number of customers.

Correct evaluation:
MATCH: YES

Question:
Show customer names and their order IDs.

Explanation:
This query joins customers and orders using customer ID
and retrieves each customer's name and the corresponding
order ID.

Correct evaluation:
MATCH: YES

Question:
Show all customers from New York.

Explanation:
This query retrieves all customer records.

Correct evaluation:
MATCH: NO

The explanation omits the requested New York filter.

Do not reject it for omitting the table name or column name.

Return exactly these three lines:

MATCH: YES or NO
CONFIDENCE: integer from 0 to 100
REASON: short explanation

USER QUESTION:
{question}

SQL EXPLANATION:
{sql_explanation}
"""

        response = self.llm.generate_text(prompt)

        match_result = re.search(
            r"MATCH:\s*(YES|NO)",
            response,
            re.IGNORECASE,
        )

        confidence_result = re.search(
            r"CONFIDENCE:\s*(\d{1,3})",
            response,
            re.IGNORECASE,
        )

        reason_result = re.search(
            r"REASON:\s*(.*)",
            response,
            re.IGNORECASE,
        )

        if not match_result or not confidence_result:
            return {
                "match": False,
                "confidence": 0,
                "reason": "Unable to parse the LLM evaluation.",
                "raw_evaluation": response,
            }

        confidence = min(
            100,
            int(confidence_result.group(1)),
        )

        return {
            "match": match_result.group(1).upper() == "YES",
            "confidence": confidence,
            "reason": (
                reason_result.group(1).strip()
                if reason_result
                else "No reason provided."
            ),
            "raw_evaluation": response,
        }


if __name__ == "__main__":
    validator = IntentValidator()

    question = "Show all customers from New York."

    explanation = (
        "Retrieve all customer records where "
        "the city is New York."
    )

    result = validator.validate_intent(
        question,
        explanation,
    )

    print("INTENT VALIDATION")
    print("=================")
    print("MATCH:", result["match"])
    print("CONFIDENCE:", result["confidence"])
    print("REASON:", result["reason"])
