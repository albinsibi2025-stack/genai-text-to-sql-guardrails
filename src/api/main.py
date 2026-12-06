
import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from src.api.logging_config import configure_logging
from src.generation.text_to_sql_pipeline import TextToSQLPipeline


logger = configure_logging()


app = FastAPI(
    title="Text-to-SQL with Guardrails API",
    description=(
        "Natural-language database querying with SQL validation, "
        "back-translation and intent verification."
    ),
    version="1.0.0",
)


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Natural-language database question.",
    )


class QueryResponse(BaseModel):
    question: str
    generated_sql: str | None
    sql_explanation: str | None
    intent_validation: dict | None
    result: dict | None
    success: bool
    message: str


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        response.headers["X-Request-ID"] = request_id

        logger.info(
            f"{request.method} {request.url.path} "
            f"status={response.status_code} "
            f"duration_ms={duration_ms}",
            extra={"request_id": request_id},
        )

        return response

    except Exception:
        logger.exception(
            f"Unhandled error for {request.method} {request.url.path}",
            extra={"request_id": request_id},
        )
        raise


@app.get("/")
def root():
    return {
        "name": "Text-to-SQL with Guardrails API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "text-to-sql-api",
    }


@app.post("/query", response_model=QueryResponse)
def execute_query(request: Request, body: QueryRequest):
    request_id = request.state.request_id

    try:
        logger.info(
            "Processing natural-language query.",
            extra={"request_id": request_id},
        )

        pipeline = TextToSQLPipeline()
        response = pipeline.run(body.question)

        logger.info(
            f"Query processing completed. success={response['success']}",
            extra={"request_id": request_id},
        )

        return response

    except ValueError as exc:
        logger.warning(
            f"Invalid query request: {exc}",
            extra={"request_id": request_id},
        )

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception:
        logger.exception(
            "Query processing failed.",
            extra={"request_id": request_id},
        )

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing the query.",
        )
