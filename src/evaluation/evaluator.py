
from pathlib import Path
from datetime import datetime, timezone
import json
from typing import Any

from src.database.sql_executor import SQLExecutor
from src.generation.text_to_sql_pipeline import TextToSQLPipeline


BASE_DIR = Path(__file__).resolve().parents[2]

DEFAULT_DATASET = (
    BASE_DIR / "data" / "eval" / "evaluation_dataset.json"
)

DEFAULT_REPORT = (
    BASE_DIR / "data" / "eval" / "evaluation_report.json"
)


class ExecutionAccuracyEvaluator:
    """Evaluate Text-to-SQL using database execution results."""

    def __init__(
        self,
        pipeline=None,
        sql_executor=None,
        dataset_path: Path = DEFAULT_DATASET,
        report_path: Path = DEFAULT_REPORT,
    ):
        self.pipeline = pipeline or TextToSQLPipeline()
        self.sql_executor = sql_executor or SQLExecutor()
        self.dataset_path = Path(dataset_path)
        self.report_path = Path(report_path)

    def load_dataset(self) -> list[dict[str, Any]]:
        """Load and validate evaluation examples."""

        if not self.dataset_path.exists():
            raise FileNotFoundError(
                f"Evaluation dataset not found: {self.dataset_path}"
            )

        with self.dataset_path.open(
            "r", encoding="utf-8"
        ) as file:
            dataset = json.load(file)

        if not isinstance(dataset, list):
            raise ValueError("Evaluation dataset must be a JSON list.")

        required = {"id", "question", "expected_sql", "category"}
        seen_ids = set()

        for index, example in enumerate(dataset):
            if not isinstance(example, dict):
                raise ValueError(
                    f"Invalid evaluation example at index {index}."
                )

            missing = required - example.keys()

            if missing:
                raise ValueError(
                    f"Evaluation example at index {index} "
                    f"is missing fields: {sorted(missing)}"
                )

            for field in required:
                if not isinstance(example[field], str) or not example[field].strip():
                    raise ValueError(
                        f"Evaluation example at index {index} "
                        f"has an invalid '{field}' field."
                    )

            if example["id"] in seen_ids:
                raise ValueError(
                    f"Duplicate evaluation ID: {example['id']}"
                )

            seen_ids.add(example["id"])

        return dataset

    @staticmethod
    def _normalize_rows(rows: list[list[Any]]) -> list[str]:
        """Normalize database values and ignore row ordering."""

        normalized = [
            json.dumps(row, sort_keys=True, default=str)
            for row in rows
        ]

        return sorted(normalized)

    def evaluate_example(
        self,
        example: dict[str, Any],
    ) -> dict[str, Any]:
        """Evaluate one natural-language SQL example."""

        result = {
            "id": example["id"],
            "question": example["question"],
            "category": example["category"],
            "generated_sql": None,
            "expected_sql": example["expected_sql"],
            "passed": False,
            "error": None,
        }

        try:
            pipeline_result = self.pipeline.run(
                example["question"]
            )

            result["generated_sql"] = (
                pipeline_result.get("generated_sql")
            )

            if not pipeline_result.get("success"):
                result["error"] = pipeline_result.get(
                    "message", "Pipeline execution failed."
                )
                return result

            generated_result = pipeline_result.get("result")

            if not generated_result:
                result["error"] = (
                    "Pipeline did not return execution results."
                )
                return result

            expected_result = self.sql_executor.execute(
                example["expected_sql"]
            )

            if not generated_result.get("success"):
                result["error"] = (
                    "Generated SQL execution was unsuccessful."
                )
                return result

            if not expected_result.get("success"):
                result["error"] = (
                    "Expected SQL execution was unsuccessful."
                )
                return result

            if (
                generated_result.get("truncated")
                or expected_result.get("truncated")
            ):
                result["error"] = (
                    "Cannot evaluate truncated query results."
                )
                return result

            generated_rows = self._normalize_rows(
                generated_result["rows"]
            )

            expected_rows = self._normalize_rows(
                expected_result["rows"]
            )

            result["passed"] = (
                generated_rows == expected_rows
            )

            if not result["passed"]:
                result["error"] = (
                    "Generated SQL results do not match "
                    "expected SQL results."
                )

        except Exception as exc:
            result["error"] = str(exc)

        return result

    @staticmethod
    def build_summary(
        results: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Calculate overall and category-wise accuracy."""

        total = len(results)
        passed = sum(
            1 for result in results if result["passed"]
        )
        failed = total - passed

        category_stats = {}

        for result in results:
            category = result["category"]

            if category not in category_stats:
                category_stats[category] = {
                    "total": 0,
                    "passed": 0,
                    "failed": 0,
                    "accuracy": 0.0,
                }

            category_stats[category]["total"] += 1

            if result["passed"]:
                category_stats[category]["passed"] += 1
            else:
                category_stats[category]["failed"] += 1

        for stats in category_stats.values():
            stats["accuracy"] = round(
                stats["passed"] / stats["total"] * 100, 2
            )

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "accuracy": round(
                passed / total * 100, 2
            ) if total else 0.0,
            "category_wise": category_stats,
        }

    def save_report(
        self,
        results: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Save a timestamped JSON evaluation report."""

        report = {
            "evaluated_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "summary": self.build_summary(results),
            "results": results,
        }

        self.report_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with self.report_path.open(
            "w", encoding="utf-8"
        ) as file:
            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False,
            )

        return report

    def evaluate(self) -> list[dict[str, Any]]:
        """Evaluate every example in the dataset."""

        dataset = self.load_dataset()

        return [
            self.evaluate_example(example)
            for example in dataset
        ]


if __name__ == "__main__":
    evaluator = ExecutionAccuracyEvaluator()

    results = evaluator.evaluate()
    report = evaluator.save_report(results)

    print("\nEXECUTION ACCURACY RESULTS")
    print("==========================")

    for result in results:
        status = "PASS" if result["passed"] else "FAIL"

        print(
            f"{result['id']} | {status} | "
            f"{result['question']}"
        )

        if result["error"]:
            print("  Error:", result["error"])

    summary = report["summary"]

    print("\nEVALUATION SUMMARY")
    print("==================")
    print(f"Total cases : {summary['total']}")
    print(f"Passed      : {summary['passed']}")
    print(f"Failed      : {summary['failed']}")
    print(f"Accuracy    : {summary['accuracy']}%")

    print("\nCATEGORY-WISE ACCURACY")
    print("======================")

    for category, stats in summary["category_wise"].items():
        print(
            f"{category} | "
            f"{stats['passed']}/{stats['total']} passed | "
            f"{stats['accuracy']}%"
        )

    print("\nReport saved to:")
    print(evaluator.report_path)
