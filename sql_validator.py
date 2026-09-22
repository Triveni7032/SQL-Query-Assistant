"""
sql_validator.py
The core safety guardrail: parses generated SQL with sqlglot and rejects
anything that isn't a clean, single, read-only SELECT statement against
whitelisted tables.

Requires:
    pip install sqlglot
"""

import re

import sqlglot
from sqlglot import exp


DEFAULT_ROW_LIMIT = 1000

FORBIDDEN_KEYWORDS = {
    "insert",
    "update",
    "delete",
    "drop",
    "alter",
    "truncate",
    "grant",
    "revoke",
    "create",
    "replace",
    "attach",
    "detach",
    "pragma",
    "vacuum",
    "exec",
    "execute",
    "call",
}

# Function names that could be used for file I/O / system access
FORBIDDEN_FUNCTIONS = {
    "load_extension",
    "readfile",
    "writefile",
    "xp_cmdshell",
    "sys_exec",
}


class ValidationError(Exception):
    """Raised with a human-readable reason when a query is rejected."""
    pass


def _reject(reason: str) -> None:
    raise ValidationError(reason)


def _check_no_multi_statement(sql: str) -> None:
    """Reject semicolon-stacked multiple statements."""

    stripped = sql.strip()

    if stripped.endswith(";"):
        stripped = stripped[:-1]

    if ";" in stripped:
        _reject(
            "Multiple statements detected "
            "(semicolon-stacking is not allowed)."
        )


def _check_no_comment_injection(sql: str) -> None:
    """Reject SQL comment markers."""

    if "--" in sql or "/*" in sql or "*/" in sql:
        _reject(
            "SQL comments are not allowed in generated queries."
        )


def _check_forbidden_keywords(sql: str) -> None:
    tokens = re.findall(
        r"[a-zA-Z_]+",
        sql.lower()
    )

    hit = FORBIDDEN_KEYWORDS.intersection(tokens)

    if hit:
        _reject(
            f"Forbidden keyword(s) detected: "
            f"{', '.join(sorted(hit))}"
        )


def _check_forbidden_functions(sql: str) -> None:
    """Check for dangerous function names."""

    tokens = set(
        re.findall(
            r"[a-zA-Z_]+",
            sql.lower()
        )
    )

    hit = FORBIDDEN_FUNCTIONS.intersection(tokens)

    if hit:
        _reject(
            f"Forbidden function call detected: "
            f"{', '.join(sorted(hit))}"
        )


def _check_is_select_only(parsed: exp.Expression) -> None:

    if not isinstance(parsed, exp.Select):
        _reject(
            f"Only SELECT statements are allowed, "
            f"got: {type(parsed).__name__}"
        )


def _check_table_whitelist(
    parsed: exp.Expression,
    allowed_tables: set[str]
) -> None:

    referenced = {
        table.name.lower()
        for table in parsed.find_all(exp.Table)
    }

    disallowed = referenced - allowed_tables

    if disallowed:
        _reject(
            "Query references non-whitelisted table(s): "
            + ", ".join(sorted(disallowed))
        )


def _ensure_row_limit(
    parsed: exp.Select,
    max_limit: int = DEFAULT_ROW_LIMIT
) -> exp.Select:
    """Adds a LIMIT if missing, or caps it if too large."""

    try:

        existing_limit = parsed.args.get("limit")

        if existing_limit is None:
            return parsed.limit(max_limit)

        requested = int(
            existing_limit.expression.this
        )

        if requested > max_limit:
            return parsed.limit(max_limit)

        return parsed

    except Exception:
        return parsed.limit(max_limit)


def validate_and_clean(
    sql: str,
    allowed_tables: set[str],
    dialect: str = "sqlite",
    max_row_limit: int = DEFAULT_ROW_LIMIT,
) -> str:
    """
    Runs the full guardrail pipeline against raw SQL.

    Returns a cleaned, safe SQL string if it passes.

    Raises ValidationError if the query fails any safety check.
    """

    if not sql or not sql.strip():
        _reject("Empty query.")

    _check_no_multi_statement(sql)

    _check_no_comment_injection(sql)

    _check_forbidden_keywords(sql)

    _check_forbidden_functions(sql)

    try:

        parsed = sqlglot.parse_one(
            sql,
            read=dialect
        )

    except Exception as exc:
        _reject(
            f"SQL failed to parse: {exc}"
        )

    _check_is_select_only(parsed)

    _check_table_whitelist(
        parsed,
        allowed_tables
    )

    parsed = _ensure_row_limit(
        parsed,
        max_row_limit
    )

    return parsed.sql(
        dialect=dialect
    )


if __name__ == "__main__":

    ALLOWED = {
        "customers",
        "orders",
        "order_items",
        "products"
    }

    good = (
        "SELECT c.name "
        "FROM customers c "
        "WHERE c.region = 'North'"
    )

    print(
        "GOOD:",
        validate_and_clean(
            good,
            ALLOWED
        )
    )

    bad_examples = [
        "DELETE FROM customers WHERE customer_id = 1",
        "SELECT * FROM customers; DROP TABLE customers;",
        "SELECT * FROM customers -- comment",
        "SELECT * FROM secret_admin_table",
        "UPDATE customers SET name = 'x'",
    ]

    for b in bad_examples:

        try:

            validate_and_clean(
                b,
                ALLOWED
            )

            print(
                "SHOULD HAVE FAILED:",
                b
            )

        except ValidationError as e:

            print(
                "BLOCKED OK:",
                b,
                "->",
                e
            )