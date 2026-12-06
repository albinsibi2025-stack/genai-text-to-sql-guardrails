
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


BASE_DIR = Path(__file__).resolve().parents[2]

DB_PATH = BASE_DIR / "data" / "database" / "text_to_sql.duckdb"


def get_database_url() -> str:
    """Return the DuckDB SQLAlchemy connection URL."""
    return f"duckdb:///{DB_PATH.as_posix()}"


def get_engine() -> Engine:
    """Create a SQLAlchemy engine for DuckDB."""
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}. "
            "Run scripts/init_db.py first."
        )

    return create_engine(
        get_database_url(),
        connect_args={"read_only": True},
    )


def test_connection() -> bool:
    """Verify that the database connection works."""
    engine = get_engine()

    try:
        with engine.connect() as connection:
            result = connection.exec_driver_sql(
                "SELECT 1"
            ).scalar_one()

            return result == 1

    finally:
        engine.dispose()


if __name__ == "__main__":
    if test_connection():
        print("SQLAlchemy connection successful!")
        print(f"Database: {DB_PATH}")
    else:
        print("Database connection failed!")
