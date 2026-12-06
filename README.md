# 🧠 Text-to-SQL with Guardrails & Hallucination Detection

<p align="center">
  <strong>Turn natural-language questions into validated, safe SQL queries using a locally hosted LLM.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/DuckDB-Database-yellow?logo=duckdb&logoColor=black" alt="DuckDB">
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-black?logo=ollama&logoColor=white" alt="Ollama">
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white" alt="Docker">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Tests-69%20Passed-success" alt="69 tests passed">
  <img src="https://img.shields.io/badge/Evaluation-10%2F10%20Passed-success" alt="10 of 10 evaluation cases passed">
  <img src="https://img.shields.io/badge/License-Not%20Specified-lightgrey" alt="License not specified">
</p>

---

## 📌 Overview

**Text-to-SQL with Guardrails & Hallucination Detection** is an AI-powered application that converts natural-language questions into SQL queries and executes them against a DuckDB database.

Instead of directly executing LLM-generated SQL, the system applies multiple validation layers to check SQL safety and whether the generated query matches the user's original intent.

The application combines:

- Local LLM-based SQL generation using Ollama.
- Schema-aware prompt engineering.
- SQL parsing and validation.
- SQL-to-natural-language back-translation.
- LLM-based intent verification and confidence scoring.
- Read-only database execution.
- Human-reviewed feedback collection.
- Execution-accuracy evaluation.
- FastAPI backend and Streamlit frontend.
- Docker-based backend deployment.

The goal is to demonstrate how an LLM application can be designed with practical validation, observability, evaluation, and deployment considerations.

## ✨ Key Features

| Feature | Description |
|---|---|
| Natural-language SQL generation | Convert user questions into SQL queries using a local LLM. |
| Schema-aware prompting | Provide database schema and relationships to guide SQL generation. |
| SQL guardrails | Reject unsupported statements, multiple statements, unauthorized tables, and unsafe functions. |
| Back-translation | Convert generated SQL into a natural-language explanation. |
| Intent validation | Compare the explanation with the original question. |
| Confidence scoring | Calculate an intent-validation confidence score and enforce a minimum threshold. |
| Read-only execution | Execute validated queries through a read-only DuckDB connection. |
| Query result handling | Return columns, rows, row counts, and truncation information. |
| Feedback flywheel | Collect human feedback and export reviewed corrections as evaluation examples. |
| Evaluation framework | Compare actual query results against expected SQL results. |
| Structured logging | Record API activity, request IDs, and execution durations. |
| Interactive frontend | Provide a Streamlit interface for asking questions and viewing results. |
| Docker deployment | Containerize and run the FastAPI backend. |

## 🏗️ System Architecture

The application uses a validation-first pipeline.

<p align="center">
  <img src="docs/architecture.png"
       alt="Text-to-SQL System Architecture"
       width="100%">
</p>
`

### Validation workflow

1. **Question processing:** Receive a natural-language question from the user.
2. **Schema inspection:** Retrieve relevant database schema information.
3. **SQL generation:** Build a schema-aware prompt and generate SQL using Ollama.
4. **SQL validation:** Parse and inspect the generated SQL before execution.
5. **Back-translation:** Explain the SQL query in plain English.
6. **Intent verification:** Check whether the explanation accurately represents the original question.
7. **Confidence threshold:** Reject mismatched queries or confidence scores below 80.
8. **Safe execution:** Execute accepted SQL using a read-only DuckDB connection.
9. **Response generation:** Return SQL, validation details, and query results.

**Important:** The validation layers provide defense in depth; they do not constitute a formal guarantee that every possible unsafe query or incorrect interpretation will be detected.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming language | Python 3.12 |
| LLM | Ollama – Llama 3.2 3B |
| LLM integration | OpenAI-compatible client, Instructor |
| Database | DuckDB |
| Database connectivity | SQLAlchemy |
| SQL parsing | sqlparse, SQLGlot |
| API framework | FastAPI |
| Frontend | Streamlit |
| Data handling | Pandas |
| Validation | Pydantic |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| HTTP communication | Requests, HTTPX |

## 🧩 SQL Guardrails

The SQL validation layer is designed to restrict generated queries to an approved read-only query environment.

### Validation checks

- Reject empty SQL statements.
- Reject multiple SQL statements.
- Reject SQL comments.
- Allow only SELECT queries and supported set operations.
- Restrict database access to approved tables.
- Validate table and schema references.
- Restrict potentially unsafe SQL functions.
- Support validated CTEs, joins, nested queries, and unions.
- Validate queries before execution.

### Read-only execution

The SQL executor adds another protection layer:

- Opens DuckDB using a read-only connection.
- Validates SQL before execution.
- Applies a configurable maximum execution-time setting.
- Limits returned rows to 100 by default.
- Detects when results are truncated.
- Returns structured query results.

## 🗄️ Database Design

The project uses DuckDB with four relational tables.

| Table | Purpose |
|---|---|
| `customers` | Customer information |
| `products` | Product catalog |
| `orders` | Customer orders |
| `order_items` | Products and quantities associated with orders |

### Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : included_in

    CUSTOMERS {
        INTEGER customer_id PK
        VARCHAR name
        VARCHAR email
        VARCHAR city
        DATE signup_date
    }

    ORDERS {
        INTEGER order_id PK
        INTEGER customer_id FK
        DATE order_date
        VARCHAR status
    }

    PRODUCTS {
        INTEGER product_id PK
        VARCHAR product_name
        VARCHAR category
        DECIMAL price
    }

    ORDER_ITEMS {
        INTEGER order_id FK
        INTEGER product_id FK
        INTEGER quantity
    }
```

### Database relationships

- One customer can place multiple orders.
- One order can contain multiple order items.
- One product can appear in multiple order items.

The database initialization script creates the sample database and inserts demonstration records.

## 📂 Project Structure

```text
genai-text-to-sql-guardrails/
│
├── data/
│   └── eval/
│       └── evaluation_dataset.json
│
├── docs/
│
├── frontend/
│   └── app.py
│
├── scripts/
│   └── init_db.py
│
├── src/
│   ├── api/
│   │   ├── logging_config.py
│   │   └── main.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   ├── schema_inspector.py
│   │   └── sql_executor.py
│   │
│   ├── evaluation/
│   │   └── evaluator.py
│   │
│   ├── feedback/
│   │   └── feedback_store.py
│   │
│   ├── generation/
│   │   ├── ollama_client.py
│   │   ├── prompt_builder.py
│   │   ├── sql_generator.py
│   │   └── text_to_sql_pipeline.py
│   │
│   ├── guardrails/
│   │   └── sql_validator.py
│   │
│   ├── models/
│   │   └── sql_response.py
│   │
│   └── validation/
│       ├── back_translation.py
│       └── intent_validator.py
│
├── tests/
│   ├── integration/
│   │   ├── test_api.py
│   │   └── test_text_to_sql_pipeline.py
│   │
│   └── unit/
│       ├── test_ollama_client.py
│       ├── test_prompt_builder.py
│       ├── test_sql_executor.py
│       └── test_sql_validator.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── README.md
```

Runtime-generated database files, feedback records, and evaluation reports are excluded from Git using `.gitignore`.

## 🚀 Getting Started

### 1. Prerequisites

Install the following:

- Python 3.12
- Git
- Ollama
- Docker Desktop (optional, for container deployment)

### 2. Clone the repository

```powershell
git clone https://github.com/albinsibi2025-stack/genai-text-to-sql-guardrails.git

cd genai-text-to-sql-guardrails
```

### 3. Create a virtual environment

```powershell
python -m venv .venv
```

Activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Then activate the environment again.

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 5. Start Ollama

Download and install Ollama from:

https://ollama.com/

Pull the model:

```powershell
ollama pull llama3.2:3b
```

Make sure the Ollama service is running.

The default API endpoint is:

```text
http://localhost:11434/v1
```

The application supports overriding the endpoint through the `OLLAMA_BASE_URL` environment variable.

For example, in PowerShell:

```powershell
$env:OLLAMA_BASE_URL = "http://localhost:11434/v1"
```

### 6. Initialize the database

```powershell
python scripts/init_db.py
```

This creates the DuckDB database and its sample tables and records.

### 7. Start the FastAPI backend

```powershell
uvicorn src.api.main:app --reload
```

Backend:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

### 8. Start the Streamlit frontend

Open another PowerShell terminal, activate the virtual environment, and run:

```powershell
streamlit run frontend/app.py
```

Frontend:

```text
http://localhost:8501
```

The frontend communicates with the FastAPI backend at `http://localhost:8000` by default. Set `API_URL` if the backend runs at a different address.

## 🖥️ Application Workflow

The Streamlit frontend provides an interface to:

1. Check backend API health.
2. Enter a question in natural language.
3. Generate SQL using the local LLM.
4. View intent-match status and confidence.
5. Inspect generated SQL.
6. Read the SQL explanation.
7. View query results in a table.
8. See when returned results have been truncated.

Example questions:

```text
Show all customers from New York.

Count all customers.

Show all products costing more than 200.

Find the average product price.

Show all completed orders.

Count orders for each customer.

Show customer names and their order IDs.

Find the total quantity of each product sold.
```

## 🔌 API Reference

Base URL:

```text
http://localhost:8000
```

### Available endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/query` | Generate, validate, and execute SQL |

### Example request

`POST /query`

```json
{
  "question": "Count all customers."
}
```

### Example response

```json
{
  "question": "Count all customers.",
  "generated_sql": "SELECT COUNT(*) AS total_customers FROM customers",
  "sql_explanation": "Counts the total number of customers.",
  "intent_validation": {
    "match": true,
    "confidence": 100,
    "reason": "The explanation matches the requested count."
  },
  "result": {
    "columns": ["total_customers"],
    "rows": [[8]],
    "row_count": 1,
    "truncated": false,
    "max_rows": 100,
    "success": true
  },
  "success": true,
  "message": "Query executed successfully."
}
```

The example illustrates the response structure; actual explanations and confidence scores are generated dynamically.

## 📊 Evaluation Results

The project includes an execution-accuracy evaluation framework with a 10-question dataset.

It evaluates generated query results against the results of expected SQL queries.

### Latest recorded evaluation

<p align="center">
  <strong>10 / 10 evaluation cases passed</strong><br>
  <strong>100% execution accuracy on the current evaluation dataset</strong>
</p>

| Category | Passed | Total | Accuracy |
|---|---:|---:|---:|
| Filtering | 4 | 4 | 100% |
| Aggregation | 4 | 4 | 100% |
| Grouping | 1 | 1 | 100% |
| Joins | 1 | 1 | 100% |
| **Overall** | **10** | **10** | **100%** |

### Run evaluation

```powershell
python -m src.evaluation.evaluator
```

The evaluation report is generated at:

```text
data/eval/evaluation_report.json
```

**Evaluation note:** The reported 100% result applies only to the current 10-case dataset. It should not be interpreted as guaranteed accuracy on unseen questions or databases.

## 🧪 Testing

The project includes unit and integration tests for the main components.

Run the full test suite:

```powershell
pytest -v
```

### Latest recorded test result

<p align="center">
  <strong>69 tests passed</strong>
</p>

Test coverage includes:

- SQL generation client.
- Prompt construction.
- SQL validation.
- SQL execution.
- End-to-end pipeline.
- FastAPI endpoints.
- Request tracking and response behavior.

The recorded result is from the completed test run; rerun the suite after making code changes.

## 🐳 Docker Deployment

The FastAPI backend can be deployed using Docker Compose.

### Build the image

```powershell
docker compose build
```

### Start the backend

```powershell
docker compose up -d
```

### Check container status

```powershell
docker compose ps
```

### View logs

```powershell
docker compose logs -f
```

### Stop the container

```powershell
docker compose down
```

### Docker architecture

```mermaid
flowchart TD
    A["Client / Streamlit Frontend"] --> B["Dockerized FastAPI"]
    B --> C["Ollama on Host"]
    B --> D["DuckDB Data Volume"]
    B --> E["SQL Guardrails and Validation"]
```

The Docker Compose configuration runs the backend API. The Streamlit frontend is started separately using the local Python environment.

The container connects to Ollama on the host through:

```text
http://host.docker.internal:11434/v1
```

## 🔄 Feedback Flywheel

The feedback component supports human-reviewed improvements to the evaluation dataset.

Its workflow is:

1. Collect feedback on generated SQL.
2. Store feedback records in JSONL format.
3. Review incorrect results.
4. Add a corrected SQL query.
5. Mark the feedback as reviewed.
6. Export eligible reviewed corrections as evaluation examples.

This creates a feedback-to-evaluation workflow that helps identify weaknesses and improve testing.

**Note:** The current implementation does not automatically retrain or fine-tune the LLM.

## 🔐 Security and Reliability Considerations

The project includes several defensive measures:

- SQL validation before execution.
- Read-only DuckDB connections.
- Approved table restrictions.
- Restricted SQL function allowlist.
- Multiple-statement rejection.
- Intent verification before execution.
- Confidence threshold enforcement.
- Query result limits.
- Execution-time configuration.
- Structured API logging.
- Request ID tracking.
- Generic API error responses.

These measures reduce common risks associated with executing LLM-generated SQL. They should be treated as defense in depth rather than a substitute for a security review before production use.

## ⚠️ Current Limitations

- The application uses a local DuckDB database rather than a production PostgreSQL deployment.
- Intent verification relies on an LLM and can vary between runs.
- Evaluation currently covers a small sample dataset.
- The feedback workflow requires human review.
- The SQL validator supports a defined subset of SQL rather than every possible SQL construct.
- The Docker setup containerizes the backend, not the Streamlit frontend.

## 🛣️ Future Improvements

- PostgreSQL support.
- Larger and more diverse evaluation datasets.
- Automated regression testing from reviewed feedback.
- More comprehensive schema-aware retrieval.
- Improved intent-validation reliability.
- Authentication and role-based access control.
- Frontend containerization.
- Production monitoring and deployment automation.

## 🎯 Skills Demonstrated

- Natural-language-to-SQL generation.
- Schema-aware prompt engineering.
- Local LLM integration.
- Structured LLM outputs.
- SQL parsing and validation.
- Read-only database execution.
- SQL back-translation.
- Hallucination and intent-mismatch detection.
- Confidence scoring.
- Multi-layer guardrails.
- Feedback collection and evaluation.
- Execution-accuracy testing.
- FastAPI development.
- Streamlit application development.
- Structured logging and request tracking.
- Docker and Docker Compose.

## 👨‍💻 Author

**Albin Sibi**

GitHub: [@albinsibi2025-stack](https://github.com/albinsibi2025-stack)

Project repository: [genai-text-to-sql-guardrails](https://github.com/albinsibi2025-stack/genai-text-to-sql-guardrails)

---

<p align="center">
  <strong>Built to explore safer, more reliable LLM-powered database applications.</strong>
</p>