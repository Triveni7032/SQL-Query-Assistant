"""
test_sql_validator.py

Tests for sql_validator.py
"""

import pytest

from sql_validator import (
    ValidationError,
    validate_and_clean,
)


ALLOWED_TABLES = {
    "customers",
    "orders",
    "order_items",
    "products",
}


def test_valid_select_query():
    sql = "SELECT name FROM customers"

    result = validate_and_clean(
        sql,
        allowed_tables=ALLOWED_TABLES,
    )

    assert "SELECT" in result.upper()
    assert "customers" in result


def test_valid_join_query():
    sql = """
    SELECT c.name, o.total_amount
    FROM customers c
    JOIN orders o
    ON c.customer_id = o.customer_id
    """

    result = validate_and_clean(
        sql,
        allowed_tables=ALLOWED_TABLES,
    )

    assert "JOIN" in result.upper()
    assert "LIMIT" in result.upper()


def test_limit_is_added():
    sql = "SELECT * FROM customers"

    result = validate_and_clean(
        sql,
        allowed_tables=ALLOWED_TABLES,
    )

    assert "LIMIT" in result.upper()


def test_large_limit_is_capped():
    sql = "SELECT * FROM customers LIMIT 5000"

    result = validate_and_clean(
        sql,
        allowed_tables=ALLOWED_TABLES,
    )

    assert "LIMIT 1000" in result.upper()


def test_delete_query_is_blocked():
    sql = "DELETE FROM customers"

    with pytest.raises(ValidationError):
        validate_and_clean(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )


def test_update_query_is_blocked():
    sql = "UPDATE customers SET name = 'Test'"

    with pytest.raises(ValidationError):
        validate_and_clean(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )


def test_drop_query_is_blocked():
    sql = "DROP TABLE customers"

    with pytest.raises(ValidationError):
        validate_and_clean(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )


def test_multiple_statements_are_blocked():
    sql = "SELECT * FROM customers; DROP TABLE customers;"

    with pytest.raises(ValidationError):
        validate_and_clean(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )


def test_sql_comments_are_blocked():
    sql = "SELECT * FROM customers -- comment"

    with pytest.raises(ValidationError):
        validate_and_clean(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )


def test_unknown_table_is_blocked():
    sql = "SELECT * FROM secret_table"

    with pytest.raises(ValidationError):
        validate_and_clean(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )


def test_empty_query_is_blocked():
    sql = ""

    with pytest.raises(ValidationError):
        validate_and_clean(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )


def test_role_based_table_restriction():
    sql = "SELECT * FROM customers"

    allowed_tables = {
        "products"
    }

    with pytest.raises(ValidationError):
        validate_and_clean(
            sql,
            allowed_tables=allowed_tables,
        )