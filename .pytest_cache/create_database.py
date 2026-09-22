import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "nl_to_sql.db"


def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.executescript(
        """
        DROP TABLE IF EXISTS order_items;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            signup_date DATE,
            region TEXT
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT,
            category TEXT,
            price NUMERIC
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            order_date DATE,
            status TEXT,
            total_amount NUMERIC,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );

        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            unit_price NUMERIC,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
        """
    )

    customers = [
        (1, "Ravi", "ravi@example.com", "2026-01-10", "North"),
        (2, "Priya", "priya@example.com", "2026-02-15", "South"),
        (3, "Kiran", "kiran@example.com", "2026-03-20", "East"),
        (4, "Anu", "anu@example.com", "2026-04-05", "West"),
        (5, "Rahul", "rahul@example.com", "2026-05-12", "South"),
    ]

    products = [
        (1, "Laptop", "Electronics", 75000),
        (2, "Mouse", "Electronics", 1200),
        (3, "Keyboard", "Electronics", 2500),
        (4, "Chair", "Furniture", 8000),
        (5, "Desk", "Furniture", 15000),
    ]

    orders = [
        (1, 1, "2026-01-15", "completed", 76200),
        (2, 2, "2026-02-20", "completed", 9500),
        (3, 3, "2026-03-25", "pending", 15000),
        (4, 4, "2026-04-10", "completed", 82500),
        (5, 5, "2026-05-15", "cancelled", 2500),
    ]

    order_items = [
        (1, 1, 1, 1, 75000),
        (2, 1, 2, 1, 1200),
        (3, 2, 4, 1, 8000),
        (4, 2, 2, 1, 1200),
        (5, 3, 5, 1, 15000),
        (6, 4, 1, 1, 75000),
        (7, 4, 3, 3, 2500),
        (8, 5, 3, 1, 2500),
    ]

    cursor.executemany(
        "INSERT INTO customers VALUES (?, ?, ?, ?, ?)",
        customers,
    )

    cursor.executemany(
        "INSERT INTO products VALUES (?, ?, ?, ?)",
        products,
    )

    cursor.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?)",
        orders,
    )

    cursor.executemany(
        "INSERT INTO order_items VALUES (?, ?, ?, ?, ?)",
        order_items,
    )

    conn.commit()
    conn.close()

    print(f"Database created successfully: {DB_PATH}")


if __name__ == "__main__":
    create_database()