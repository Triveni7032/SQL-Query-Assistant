"""
pipeline.py

Wires the full Text-to-SQL pipeline together:

prompt_builder
        ↓
llm_client
        ↓
sql_validator
        ↓
db_executor

Also includes basic audit logging.
"""

import logging

from db_executor import ExecutionError, execute_query
from llm_client import (
    LLMClientError,
    UnsupportedQueryError,
    generate_sql,
)
from prompt_builder import (
    build_system_prompt,
    build_user_message,
    load_schema,
)
from sql_validator import (
    ValidationError,
    validate_and_clean,
)


logger = logging.getLogger(__name__)


def ask(
    question: str,
    allowed_tables: set[str],
    conversation_context: list[str] | None = None,
) -> dict:
    """
    Complete natural-language-to-SQL pipeline.

    1. Load database schema.
    2. Build the LLM system prompt.
    3. Build the user message.
    4. Ask the LLM to generate SQL.
    5. Validate and clean the generated SQL.
    6. Execute the validated query.
    7. Return the result.
    """

    # Load schema
    schema = load_schema()

    # Build prompts
    system_prompt = build_system_prompt(
        schema=schema
    )

    user_message = build_user_message(
        question,
        conversation_context
    )

    logger.info(
        "Generating SQL for question: %s",
        question
    )

    # Generate SQL using the LLM
    try:

        raw_sql = generate_sql(
            system_prompt,
            user_message
        )

    except UnsupportedQueryError as exc:

        logger.warning(
            "Unsupported query: %s",
            question
        )

        return {
            "status": "unsupported",
            "question": question,
            "message": str(exc),
        }

    except LLMClientError as exc:

        logger.exception(
            "LLM generation failed"
        )

        return {
            "status": "error",
            "question": question,
            "message": str(exc),
        }

    # Validate SQL
    try:

        safe_sql = validate_and_clean(
            raw_sql,
            allowed_tables=allowed_tables,
            dialect=schema.get(
                "dialect",
                "sqlite"
            ),
        )

    except ValidationError as exc:

        logger.warning(
            "SQL validation blocked query: %s",
            exc
        )

        return {
            "status": "blocked",
            "question": question,
            "generated_sql": raw_sql,
            "message": str(exc),
        }

    # Execute safe SQL
    try:

        result = execute_query(
            safe_sql
        )

    except ExecutionError as exc:

        logger.exception(
            "Database execution failed"
        )

        return {
            "status": "error",
            "question": question,
            "sql": safe_sql,
            "message": str(exc),
        }

    # Audit log
    logger.info(
        "Query executed successfully: rows=%s elapsed_ms=%s",
        result.get("row_count"),
        result.get("elapsed_ms"),
    )

    return {
        "status": "success",
        "question": question,
        "sql": safe_sql,
        "columns": result["columns"],
        "rows": result["rows"],
        "row_count": result["row_count"],
        "elapsed_ms": result["elapsed_ms"],
    }