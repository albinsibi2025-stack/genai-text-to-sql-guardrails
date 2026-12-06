
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


BASE_DIR = Path(__file__).resolve().parents[2]
FEEDBACK_FILE = BASE_DIR / "data" / "eval" / "feedback.jsonl"


class FeedbackStore:
    """Store and review user feedback for Text-to-SQL evaluations."""

    def __init__(self, file_path: Path = FEEDBACK_FILE):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def save_feedback(
        self,
        question: str,
        generated_sql: str,
        is_correct: bool,
        comment: str = "",
        corrected_sql: str = "",
    ) -> dict[str, Any]:
        """Save one feedback record in JSONL format."""

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not generated_sql or not generated_sql.strip():
            raise ValueError("Generated SQL cannot be empty.")

        if not isinstance(is_correct, bool):
            raise ValueError("Feedback must be True or False.")

        if not isinstance(comment, str):
            raise ValueError("Comment must be a string.")

        if not isinstance(corrected_sql, str):
            raise ValueError("Corrected SQL must be a string.")

        if corrected_sql.strip() and is_correct:
            raise ValueError(
                "Correct feedback cannot contain corrected SQL."
            )

        record = {
            "feedback_id": str(uuid4()),
            "question": question.strip(),
            "generated_sql": generated_sql.strip(),
            "is_correct": is_correct,
            "comment": comment.strip(),
            "corrected_sql": corrected_sql.strip(),
            "reviewed": False,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        with self.file_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")

        return record

    
    def get_feedback(self) -> list[dict[str, Any]]:
        """Read feedback and migrate older records when necessary."""

        if not self.file_path.exists():
            return []

        records = []
        migrated = False

        with self.file_path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid feedback record at line {line_number}."
                    ) from exc

                if "feedback_id" not in record:
                    record["feedback_id"] = str(uuid4())
                    migrated = True

                if "reviewed" not in record:
                    record["reviewed"] = False
                    migrated = True

                records.append(record)

        if migrated:
            temporary_file = self.file_path.with_suffix(".tmp")

            with temporary_file.open("w", encoding="utf-8") as file:
                for record in records:
                    file.write(json.dumps(record) + "\n")

            temporary_file.replace(self.file_path)

        return records


    
    def get_pending_feedback(self) -> list[dict[str, Any]]:
        """Return feedback records that are awaiting review."""

        return [
            record
            for record in self.get_feedback()
            if not record.get("reviewed", False)
        ]

    def mark_as_reviewed(self, feedback_id: str) -> dict[str, Any]:
        """Mark a feedback record as reviewed and persist the change."""

        if not feedback_id or not feedback_id.strip():
            raise ValueError("Feedback ID cannot be empty.")

        records = self.get_feedback()

        for record in records:
            if record.get("feedback_id") == feedback_id:
                record["reviewed"] = True

                temporary_file = self.file_path.with_suffix(".tmp")

                with temporary_file.open("w", encoding="utf-8") as file:
                    for item in records:
                        file.write(json.dumps(item) + "\n")

                temporary_file.replace(self.file_path)
                return record

        raise ValueError(f"Feedback record not found: {feedback_id}")


    def export_evaluation_examples(self) -> list[dict[str, Any]]:
        """Export reviewed, corrected feedback as evaluation examples."""

        records = self.get_feedback()

        examples = []

        for record in records:
            if (
                record.get("is_correct") is False
                and record.get("reviewed") is True
                and record.get("corrected_sql", "").strip()
            ):
                examples.append({
                    "question": record["question"],
                    "expected_sql": record["corrected_sql"],
                    "generated_sql": record["generated_sql"],
                    "feedback_id": record["feedback_id"],
                })

        output_file = (
            BASE_DIR / "data" / "eval" / "feedback_evaluation.jsonl"
        )

        output_file.parent.mkdir(parents=True, exist_ok=True)

        with output_file.open("w", encoding="utf-8") as file:
            for example in examples:
                file.write(json.dumps(example) + "\n")

        return examples



    def get_feedback_summary(self) -> dict[str, int]:
        """Return feedback statistics."""

        records = self.get_feedback()

        correct = sum(
            record["is_correct"] is True
            for record in records
        )

        incorrect = sum(
            record["is_correct"] is False
            for record in records
        )

        reviewed = sum(
            record.get("reviewed", False) is True
            for record in records
        )

        return {
            "total": len(records),
            "correct": correct,
            "incorrect": incorrect,
            "reviewed": reviewed,
            "pending_review": len(records) - reviewed,
        }


if __name__ == "__main__":
    store = FeedbackStore()

    record = store.save_feedback(
        question="Show all customers from New York.",
        generated_sql=(
            "SELECT * FROM customers WHERE city = 'New York'"
        ),
        is_correct=True,
        comment="Generated SQL returned the expected customers.",
    )

    print("SAVED FEEDBACK")
    print("==============")
    print(json.dumps(record, indent=4))

    print("\nFEEDBACK SUMMARY")
    print("================")
    print(json.dumps(store.get_feedback_summary(), indent=4))
