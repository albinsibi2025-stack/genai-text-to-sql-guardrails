
from sqlalchemy import text

from src.database.connection import get_engine


class SchemaInspector:
    """Discover database tables, columns and data types."""

    def __init__(self):
        self.engine = get_engine()

    def get_tables(self) -> list[str]:
        """Return all available base tables."""

        query = text("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'main'
              AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """)

        with self.engine.connect() as connection:
            result = connection.execute(query)
            return [row[0] for row in result.fetchall()]

    def get_table_schema(self, table_name: str) -> list[dict]:
        """Return column information for a table."""

        if table_name not in self.get_tables():
            raise ValueError(f"Table '{table_name}' does not exist.")

        query = text("""
            SELECT
                c.column_name,
                c.data_type,
                c.is_nullable,
                CASE
                    WHEN tc.constraint_type = 'PRIMARY KEY' THEN TRUE
                    ELSE FALSE
                END AS is_primary_key
            FROM information_schema.columns AS c
            LEFT JOIN information_schema.key_column_usage AS k
                ON c.table_catalog = k.table_catalog
                AND c.table_schema = k.table_schema
                AND c.table_name = k.table_name
                AND c.column_name = k.column_name
            LEFT JOIN information_schema.table_constraints AS tc
                ON k.constraint_catalog = tc.constraint_catalog
                AND k.constraint_schema = tc.constraint_schema
                AND k.constraint_name = tc.constraint_name
                AND tc.constraint_type = 'PRIMARY KEY'
            WHERE c.table_schema = 'main'
              AND c.table_name = :table_name
            ORDER BY c.ordinal_position
        """)

        with self.engine.connect() as connection:
            result = connection.execute(
                query,
                {"table_name": table_name}
            )

            return [
                {
                    "name": row.column_name,
                    "type": row.data_type,
                    "nullable": row.is_nullable == "YES",
                    "primary_key": row.is_primary_key,
                }
                for row in result.fetchall()
            ]

    def get_full_schema(self) -> dict:
        """Return schema information for every table."""

        return {
            table: self.get_table_schema(table)
            for table in self.get_tables()
        }

    def close(self):
        """Release database resources."""
        self.engine.dispose()


if __name__ == "__main__":
    inspector = SchemaInspector()

    try:
        print("DATABASE TABLES")
        print("================")

        for table in inspector.get_tables():
            print(f"\nTable: {table}")

            for column in inspector.get_table_schema(table):
                print(
                    f"  {column['name']} | "
                    f"{column['type']} | "
                    f"Nullable: {column['nullable']} | "
                    f"Primary Key: {column['primary_key']}"
                )

    finally:
        inspector.close()
