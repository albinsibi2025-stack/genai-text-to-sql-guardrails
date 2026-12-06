
from pathlib import Path

import duckdb


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Persistent database location
DB_DIR = BASE_DIR / "data" / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "text_to_sql.duckdb"


def initialize_database():
    """Create and populate the sample business database."""

    conn = duckdb.connect(str(DB_PATH))

    try:
        # Drop existing sample tables to allow clean reinitialization.
        conn.execute("DROP TABLE IF EXISTS order_items")
        conn.execute("DROP TABLE IF EXISTS orders")
        conn.execute("DROP TABLE IF EXISTS products")
        conn.execute("DROP TABLE IF EXISTS customers")

        # 1. Customers
        conn.execute("""
            CREATE TABLE customers (
                customer_id INTEGER PRIMARY KEY,
                name VARCHAR NOT NULL,
                email VARCHAR UNIQUE,
                city VARCHAR,
                signup_date DATE
            )
        """)

        # 2. Products
        conn.execute("""
            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY,
                product_name VARCHAR NOT NULL,
                category VARCHAR,
                price DECIMAL(10, 2) NOT NULL
            )
        """)

        # 3. Orders
        conn.execute("""
            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                order_date DATE NOT NULL,
                status VARCHAR
            )
        """)

        # 4. Order items
        conn.execute("""
            CREATE TABLE order_items (
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                PRIMARY KEY (order_id, product_id)
            )
        """)

        # Insert customers
        conn.executemany(
            """
            INSERT INTO customers VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "Alice Johnson", "alice@example.com", "New York", "2025-01-10"),
                (2, "Bob Smith", "bob@example.com", "Chicago", "2025-02-15"),
                (3, "Charlie Brown", "charlie@example.com", "Boston", "2025-03-20"),
                (4, "Diana Miller", "diana@example.com", "Seattle", "2025-04-05"),
                (5, "Ethan Davis", "ethan@example.com", "Austin", "2025-05-12"),
                (6, "Fiona Wilson", "fiona@example.com", "Denver", "2025-06-18"),
                (7, "George Taylor", "george@example.com", "Miami", "2025-07-22"),
                (8, "Hannah White", "hannah@example.com", "Portland", "2025-08-30"),
            ],
        )

        # Insert products
        conn.executemany(
            """
            INSERT INTO products VALUES (?, ?, ?, ?)
            """,
            [
                (1, "Laptop", "Electronics", 850.00),
                (2, "Smartphone", "Electronics", 600.00),
                (3, "Headphones", "Accessories", 120.00),
                (4, "Keyboard", "Accessories", 75.00),
                (5, "Monitor", "Electronics", 250.00),
                (6, "Mouse", "Accessories", 35.00),
            ],
        )

        # Insert orders
        conn.executemany(
            """
            INSERT INTO orders VALUES (?, ?, ?, ?)
            """,
            [
                (101, 1, "2026-01-05", "completed"),
                (102, 2, "2026-01-12", "completed"),
                (103, 1, "2026-02-08", "completed"),
                (104, 3, "2026-02-15", "completed"),
                (105, 4, "2026-03-03", "completed"),
                (106, 5, "2026-03-17", "completed"),
                (107, 2, "2026-04-02", "completed"),
                (108, 6, "2026-04-10", "pending"),
                (109, 7, "2026-05-06", "completed"),
                (110, 3, "2026-05-20", "completed"),
            ],
        )

        # Insert order items
        conn.executemany(
            """
            INSERT INTO order_items VALUES (?, ?, ?)
            """,
            [
                (101, 1, 1),
                (101, 3, 2),
                (102, 2, 1),
                (102, 4, 2),
                (103, 5, 2),
                (103, 6, 1),
                (104, 1, 1),
                (104, 6, 2),
                (105, 3, 3),
                (106, 2, 2),
                (106, 4, 1),
                (107, 1, 1),
                (107, 5, 1),
                (108, 2, 1),
                (109, 4, 3),
                (110, 1, 1),
                (110, 3, 1),
            ],
        )

        print("Database initialized successfully!")
        print(f"Database location: {DB_PATH}")

        # Display table counts
        for table in ["customers", "products", "orders", "order_items"]:
            count = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} records")

    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
