"""
db_executor.py
Executes validated, read-only SQL against the SQLite database with a timeout,
and returns rows as a list of dictionaries.

For PostgreSQL in a real deployment:
swap this for a SQLAlchemy engine created from a connection string
that points at a dedicated read-only ("readonly_bot") role.
"""

import sqlite3
import time
from pathlib import Path


DB_PATH = Path(__file__).parent / "nl_to_sql.db"
QUERY_TIMEOUT_SECONDS = 10


class ExecutionError(Exception):
    pass


def get_readonly_connection(
    db_path: Path = DB_PATH
) -> sqlite3.Connection:
    """
    Opens the SQLite file in true read-only mode.

    Any write attempt that slips past the validator
    will still fail here.
    """

    uri = f"file:{db_path}?mode=ro"

    conn = sqlite3.connect(
        uri,
        uri=True,
        timeout=QUERY_TIMEOUT_SECONDS
    )

    conn.row_factory = sqlite3.Row

    return conn


def execute_query(
    sql: str,
    db_path: Path = DB_PATH
) -> dict:
    """
    Executes a single, already-validated SELECT statement.

    Returns:
        {
            "columns": [...],
            "rows": [...],
            "row_count": N,
            "elapsed_ms": X
        }
    """

    start = time.monotonic()

    try:

        conn = get_readonly_connection(
            db_path
        )

    except sqlite3.OperationalError as exc:

        raise ExecutionError(
            f"Could not open database read-only: {exc}"
        ) from exc

    try:

        cursor = conn.execute(sql)

        rows = cursor.fetchall()

        columns = (
            [
                description[0]
                for description in cursor.description
            ]
            if cursor.description
            else []
        )

        result_rows = [
            dict(row)
            for row in rows
        ]

    except sqlite3.Error as exc:

        raise ExecutionError(
            f"Query execution failed: {exc}"
        ) from exc

    finally:

        conn.close()

    elapsed_ms = round(
        (time.monotonic() - start) * 1000,
        1
    )

    return {
        "columns": columns,
        "rows": result_rows,
        "row_count": len(result_rows),
        "elapsed_ms": elapsed_ms,
    }


if __name__ == "__main__":

    result = execute_query(
        "SELECT customer_id, name, region "
        "FROM customers LIMIT 5"
    )

    print(result)

    # Confirm that a write attempt is refused
    # at the database connection level too.

    try:

        conn = get_readonly_connection()

        conn.execute(
            "DELETE FROM customers"
        )

        conn.commit()

        print(
            "DANGER: write succeeded, "
            "this should never happen"
        )

    except sqlite3.OperationalError as e:

        print(
            "Write correctly blocked at DB level:",
            e
        )