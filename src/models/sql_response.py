from pydantic import BaseModel, Field


class SQLResponse(BaseModel):
    """Structured response containing a generated SQL query."""

    sql: str = Field(
        ...,
        description="A single read-only DuckDB SELECT query.",
        min_length=1,
    )