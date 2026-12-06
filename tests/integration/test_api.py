
from fastapi.testclient import TestClient

from src.api.main import app
from src.api import main


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_empty_question_rejected():
    response = client.post(
        "/query",
        json={"question": ""},
    )

    assert response.status_code == 422


def test_long_question_rejected():
    response = client.post(
        "/query",
        json={"question": "A" * 1001},
    )

    assert response.status_code == 422


def test_missing_question_rejected():
    response = client.post("/query", json={})

    assert response.status_code == 422


def test_successful_query(monkeypatch):
    expected = {
        "question": "Count all customers.",
        "generated_sql": "SELECT COUNT(*) FROM customers",
        "sql_explanation": "Counts all customers.",
        "intent_validation": {
            "match": True,
            "confidence": 100,
            "reason": "Intent matches.",
            "raw_evaluation": "MATCH: YES",
        },
        "result": {
            "columns": ["count"],
            "rows": [[8]],
            "row_count": 1,
            "truncated": False,
            "max_rows": 100,
            "success": True,
        },
        "success": True,
        "message": "Query executed successfully.",
    }

    class FakePipeline:
        def run(self, question):
            return {
                **expected,
                "question": question,
            }

    monkeypatch.setattr(
        main,
        "TextToSQLPipeline",
        FakePipeline,
    )

    response = client.post(
        "/query",
        json={"question": "Count all customers."},
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["generated_sql"] == expected["generated_sql"]



def test_response_contains_request_id():
    response = client.get("/health")

    assert response.status_code == 200
    assert "X-Request-ID" in response.headers

    request_id = response.headers["X-Request-ID"]

    assert len(request_id) == 36


def test_each_request_has_unique_request_id():
    first_response = client.get("/health")
    second_response = client.get("/health")

    first_id = first_response.headers["X-Request-ID"]
    second_id = second_response.headers["X-Request-ID"]

    assert first_id != second_id

