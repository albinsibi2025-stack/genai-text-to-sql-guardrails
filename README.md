\# Text-to-SQL with Guardrails and Hallucination Detection



\*\*A local LLM-powered natural-language interface for querying relational databases, featuring SQL validation, intent verification, read-only execution, and execution-accuracy evaluation.\*\*



<p align="center">



&#x20; !\[Python](https://img.shields.io/badge/Python-3.12-blue?logo=python\&logoColor=white)

&#x20; !\[FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi\&logoColor=white)

&#x20; !\[Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit\&logoColor=white)

&#x20; !\[DuckDB](https://img.shields.io/badge/DuckDB-Database-yellow?logo=duckdb\&logoColor=black)

&#x20; !\[Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker\&logoColor=white)

&#x20; !\[Tests](https://img.shields.io/badge/Tests-69%20Passed-brightgreen)



</p>



\---



\## Overview



This project implements a natural-language-to-SQL system that allows users to query a relational database using ordinary English questions.



Instead of manually writing SQL, users can enter questions through a Streamlit interface. A locally hosted Large Language Model (LLM) generates the SQL query, which then passes through multiple validation layers before execution.



The system is designed to reduce common Text-to-SQL risks, including:



\- Incorrect SQL generation.

\- Queries that do not match the user's original intent.

\- Unsafe or unsupported SQL statements.

\- Unverified LLM-generated explanations.

\- Incorrect query execution results.



The application uses \*\*Ollama with Llama 3.2 3B\*\*, DuckDB, SQLAlchemy, FastAPI, and Streamlit.



\## Key Features



\### 1. Natural Language to SQL

\- Convert natural-language questions into SQL queries.

\- Schema-aware prompt construction.

\- Structured SQL generation using Instructor.

\- Support for filtering, aggregation, grouping, and joins.



\### 2. SQL Guardrails

\- SQL parsing and validation using `sqlparse` and `sqlglot`.

\- Reject multiple SQL statements.

\- Restrict execution to permitted tables.

\- Reject unsupported statement types and unsafe functions.

\- Restrict access to approved database schemas.

\- Allow only supported read-only SELECT queries and set operations.



\### 3. SQL Back-Translation

\- Convert generated SQL into a natural-language explanation.

\- Explain selected data, filters, joins, and query operations.

\- Provide an additional interpretation layer before execution.



\### 4. Intent Validation and Confidence Scoring

\- Compare the original question with the SQL explanation.

\- Check whether the generated query preserves the user's intended meaning.

\- Evaluate filters, grouping, aggregation, sorting, and other requested conditions.

\- Reject queries that fail intent validation.

\- Apply a minimum confidence threshold of 80%.



\### 5. Read-Only Database Execution

\- Execute validated queries against DuckDB.

\- Use a read-only database connection.

\- Apply a configurable result-row limit.

\- Configure DuckDB query execution time limits.

\- Return structured query results and truncation information.



\### 6. Feedback Flywheel

\- Store user feedback in JSONL format.

\- Track correct and incorrect SQL generations.

\- Support corrected SQL submissions.

\- Track reviewed and pending feedback.

\- Export reviewed, corrected examples into an evaluation dataset.



Feedback is human-reviewed before being used as evaluation data. It does not automatically retrain the language model.



\### 7. Execution-Accuracy Evaluation

\- Evaluate generated SQL against expected SQL results.

\- Compare actual database results rather than relying only on SQL string similarity.

\- Categorize evaluation cases.

\- Generate JSON evaluation reports.

\- Measure execution accuracy.



\### 8. Streamlit Frontend

\- Natural-language query input.

\- Generated SQL display.

\- SQL explanation.

\- Intent match and confidence score.

\- Query result visualization.

\- Backend health check.



\### 9. FastAPI Backend

\- REST API for SQL generation and execution.

\- Request validation using Pydantic.

\- Structured JSON logging.

\- Unique request IDs.

\- Request-duration tracking.

\- HTTP error handling.



\### 10. Docker Deployment

\- Containerized FastAPI application.

\- Docker Compose configuration.

\- Connection to Ollama running on the host machine.

\- Persistent DuckDB and evaluation data through a bind mount.



\---



\## Architecture



```mermaid

flowchart TD

&#x20;   A\[User] --> B\[Streamlit Frontend]

&#x20;   B --> C\[FastAPI API]

&#x20;   C --> D\[Schema-Aware Prompt Builder]

&#x20;   D --> E\[Ollama - Llama 3.2 3B]

&#x20;   E --> F\[Generated SQL]

&#x20;   F --> G\[SQL Guardrails]

&#x20;   G --> H\[SQL Back-Translation]

&#x20;   H --> I\[Intent Validation]

&#x20;   I --> J{Match and Confidence >= 80?}

&#x20;   J -->|No| K\[Reject Query]

&#x20;   J -->|Yes| L\[Read-Only SQL Executor]

&#x20;   L --> M\[DuckDB Database]

&#x20;   M --> N\[Query Results]

&#x20;   N --> C

&#x20;   C --> B

&#x20;   B --> O\[Display SQL and Results]

```



\### Query Processing Workflow



1\. The user submits a natural-language question.

2\. FastAPI receives and validates the request.

3\. The prompt builder retrieves the database schema.

4\. Ollama generates a structured SQL query.

5\. SQL guardrails inspect the generated statement.

6\. The back-translation component explains the SQL.

7\. The intent validator compares the explanation with the original question.

8\. Queries failing intent validation or the confidence threshold are rejected.

9\. Approved SQL is executed using the read-only DuckDB connection.

10\. The API returns the SQL, explanation, validation details, and query results.



\---



\## Technology Stack



| Category | Technology |

|---|---|

| Programming Language | Python 3.12 |

| LLM | Ollama |

| Language Model | Llama 3.2 3B |

| Structured Output | Instructor |

| Database | DuckDB |

| Database Integration | SQLAlchemy |

| SQL Parsing | sqlparse |

| SQL Validation | SQLGlot |

| Backend | FastAPI |

| Frontend | Streamlit |

| Data Processing | Pandas |

| HTTP Client | Requests, HTTPX |

| Configuration | Pydantic, python-dotenv |

| Testing | Pytest, pytest-cov |

| Containerization | Docker, Docker Compose |



\---



\## Project Structure



```text

genai-text-to-sql-guardrails/

│

├── data/

│   ├── database/

│   │   └── text\_to\_sql.duckdb

│   │

│   └── eval/

│       ├── evaluation\_dataset.json

│       ├── evaluation\_report.json

│       ├── feedback.jsonl

│       └── feedback\_evaluation.jsonl

│

├── docs/

│

├── frontend/

│   └── app.py

│

├── scripts/

│   └── init\_db.py

│

├── src/

│   ├── api/

│   │   ├── main.py

│   │   └── logging\_config.py

│   │

│   ├── database/

│   │   ├── connection.py

│   │   └── sql\_executor.py

│   │

│   ├── evaluation/

│   │   └── evaluator.py

│   │

│   ├── feedback/

│   │   └── feedback\_store.py

│   │

│   ├── generation/

│   │   ├── ollama\_client.py

│   │   ├── prompt\_builder.py

│   │   └── text\_to\_sql\_pipeline.py

│   │

│   ├── guardrails/

│   │   └── sql\_validator.py

│   │

│   ├── models/

│   │   └── sql\_response.py

│   │

│   └── validation/

│       ├── back\_translation.py

│       └── intent\_validator.py

│

├── tests/

│   ├── unit/

│   └── integration/

│

├── .dockerignore

├── .env.example

├── .gitignore

├── docker-compose.yml

├── Dockerfile

├── pytest.ini

├── requirements.txt

└── README.md

```



\---



\## Getting Started



\### Prerequisites



Install the following:



\- Python 3.12

\- Ollama

\- Docker Desktop (for containerized deployment)

\- Git



\### 1. Clone the Repository



```bash

git clone https://github.com/albinsibi2025-stack/genai-text-to-sql-guardrails.git



cd genai-text-to-sql-guardrails

```



\### 2. Create a Virtual Environment



```bash

python -m venv .venv

```



Activate it on Windows PowerShell:



```powershell

.venv\\Scripts\\Activate.ps1

```



If PowerShell blocks activation, use:



```powershell

Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

```



\### 3. Install Dependencies



```bash

pip install -r requirements.txt

```



\### 4. Start Ollama



Download and install Ollama from:



https://ollama.com/



Pull the model:



```bash

ollama pull llama3.2:3b

```



Make sure the Ollama service is running locally.



\### 5. Initialize the Database



```bash

python scripts/init\_db.py

```



This initializes the DuckDB database and sample relational tables.



\### 6. Start the FastAPI Backend



```bash

uvicorn src.api.main:app --host 127.0.0.1 --port 8000 --reload

```



API documentation:



http://localhost:8000/docs



Health endpoint:



http://localhost:8000/health



\### 7. Start the Streamlit Frontend



Open another terminal, activate the virtual environment, and run:



```bash

streamlit run frontend/app.py

```



Open:



http://localhost:8501



The frontend communicates with the FastAPI backend at `http://localhost:8000` by default.



\---



\## Database Schema



The project uses a sample DuckDB database containing four related tables.



| Table | Description |

|---|---|

| customers | Customer details and location |

| products | Product information and pricing |

| orders | Customer orders and status |

| order\_items | Products and quantities associated with orders |



\### Relationships



```mermaid

erDiagram

&#x20;   CUSTOMERS ||--o{ ORDERS : places

&#x20;   ORDERS ||--o{ ORDER\_ITEMS : contains

&#x20;   PRODUCTS ||--o{ ORDER\_ITEMS : included\_in

```



These relationships support filtering, aggregations, grouping, and multi-table joins.



\---



\## API Reference



Base URL:



```text

http://localhost:8000

```



| Method | Endpoint | Description |

|---|---|---|

| GET | `/` | API information |

| GET | `/health` | Health check |

| POST | `/query` | Generate, validate, and execute SQL |

| GET | `/docs` | Interactive API documentation |



\### Example API Request



\*\*POST `/query`\*\*



Request:



```json

{

&#x20; "question": "Count all customers."

}

```



Example response:



```json

{

&#x20; "question": "Count all customers.",

&#x20; "generated\_sql": "SELECT COUNT(\*) AS total\_customers FROM customers",

&#x20; "sql\_explanation": "This SQL query counts the total number of customers.",

&#x20; "intent\_validation": {

&#x20;   "match": true,

&#x20;   "confidence": 100,

&#x20;   "reason": "The explanation accurately conveys the requested operation."

&#x20; },

&#x20; "result": {

&#x20;   "columns": \[

&#x20;     "total\_customers"

&#x20;   ],

&#x20;   "rows": \[

&#x20;     \[8]

&#x20;   ],

&#x20;   "row\_count": 1,

&#x20;   "truncated": false,

&#x20;   "max\_rows": 100,

&#x20;   "success": true

&#x20; },

&#x20; "success": true,

&#x20; "message": "Query executed successfully."

}

```



\*The response is an illustrative example of a successful query.\*



\---



\## Example Natural-Language Queries



The application supports different SQL query patterns.



| Category | Example |

|---|---|

| Filtering | Show all customers from New York. |

| Aggregation | Count all customers. |

| Aggregation | Calculate the average product price. |

| Filtering | Show products costing more than 200. |

| Grouping | Count orders for each customer. |

| Joins | Show customer names and order IDs. |

| Aggregation | Calculate the total quantity sold for each product. |

| Filtering | Show all completed orders. |



\---



\## Evaluation Results



The project includes a 10-case execution-accuracy evaluation dataset.



\### Latest Evaluation



| Metric | Result |

|---|---:|

| Total Evaluation Cases | 10 |

| Passed | 10 |

| Failed | 0 |

| Execution Accuracy | 100% |



\### Category-Wise Results



| Category | Passed | Accuracy |

|---|---:|---:|

| Filtering | 4/4 | 100% |

| Aggregation | 4/4 | 100% |

| Grouping | 1/1 | 100% |

| Joins | 1/1 | 100% |



Evaluation reports are generated at:



```text

data/eval/evaluation\_report.json

```



Run the evaluation:



```bash

python -m src.evaluation.evaluator

```



\*\*Note:\*\* The 100% result applies to the current 10-case evaluation dataset. It does not guarantee the same accuracy for unseen questions or databases.



\---



\## Automated Testing



The project uses Pytest for unit and integration testing.



Run the complete test suite:



```bash

pytest -v

```



\### Latest Test Results



!\[Tests](https://img.shields.io/badge/Pytest-69%20Passed-brightgreen)



| Metric | Result |

|---|---:|

| Total Tests | 69 |

| Passed | 69 |

| Failed | 0 |



The tests cover SQL validation, database execution, generation components, feedback management, evaluation, and API behavior.



\---



\## Docker Deployment



The FastAPI backend can be deployed using Docker Compose.



\### 1. Ensure Ollama Is Running



Make sure the Ollama service is running on the host and that the `llama3.2:3b` model is available.



\### 2. Build the Docker Image



```bash

docker compose build

```



\### 3. Start the API Container



```bash

docker compose up -d

```



\### 4. Check Container Status



```bash

docker compose ps

```



\### 5. View Container Logs



```bash

docker compose logs -f text-to-sql-api

```



\### 6. Test the API



```text

http://localhost:8000/health

```



\### Docker Configuration



The Docker Compose configuration:



\- Exposes the API on port `8000`.

\- Connects the container to host Ollama through `host.docker.internal`.

\- Mounts the local `data` directory for persistent database and evaluation storage.

\- Configures automatic container restart unless manually stopped.



The current Docker Compose configuration runs the FastAPI backend. The Streamlit frontend is launched separately using the local Python environment.



To stop the API container:



```bash

docker compose down

```



\---



\## Security and Reliability Considerations



This project implements multiple defensive layers:



\- \*\*Statement restrictions:\*\* Only permitted read-only SQL statement types are accepted.

\- \*\*Table restrictions:\*\* Database access is limited to approved tables.

\- \*\*Read-only execution:\*\* SQLAlchemy connects to DuckDB in read-only mode.

\- \*\*Query limits:\*\* Results are capped to avoid excessively large responses.

\- \*\*Execution timeout:\*\* DuckDB query execution time is configured.

\- \*\*Intent verification:\*\* Generated SQL is checked against the original question.

\- \*\*Confidence threshold:\*\* Low-confidence or mismatched queries are rejected.

\- \*\*Request tracking:\*\* Unique request IDs support request-level log correlation.

\- \*\*Error handling:\*\* API responses avoid exposing internal exception details.



These layers provide defense in depth. They should not be considered a substitute for comprehensive security testing before production deployment.



\---



\## Limitations and Future Improvements



Potential future enhancements include:



\- Expand the evaluation dataset with more complex and diverse queries.

\- Improve intent-validation consistency across different LLM responses.

\- Add support for PostgreSQL.

\- Introduce database-specific schema discovery.

\- Add authentication and role-based access control.

\- Add more comprehensive SQL security testing.

\- Improve monitoring and observability.

\- Add automated deployment and CI/CD workflows.



\---



\## Skills Demonstrated



\- Generative AI and Large Language Models

\- Retrieval of database schema context for prompt construction

\- Natural Language to SQL generation

\- Structured LLM output with Instructor

\- SQL parsing and validation

\- SQL guardrails and read-only database execution

\- SQL back-translation

\- Intent verification and confidence scoring

\- Hallucination and incorrect-query detection

\- Human-reviewed feedback workflows

\- Execution-accuracy evaluation

\- FastAPI backend development

\- Streamlit frontend development

\- Docker containerization

\- Automated testing with Pytest

\- Structured logging and request tracking



\---



\## Author



\*\*Albin Sibi\*\*



GitHub: \[@albinsibi2025-stack](https://github.com/albinsibi2025-stack)



\---



\## License



A license has not yet been specified for this repository.

