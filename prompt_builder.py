"""
prompt_builder.py
Builds the system prompt fed to the LLM: schema grounding + few-shot examples + rules.
Also supports injecting recent conversation context for follow-up questions.
"""

import json
from pathlib import Path

SCHEMA_PATH = Path(__file__).parent / "schema.json"
EXAMPLES_PATH = Path(__file__).parent / "examples.json"


def load_schema(schema_path: Path = SCHEMA_PATH) -> dict:
    with open(schema_path) as f:
        return json.load(f)


def load_examples(examples_path: Path = EXAMPLES_PATH) -> list[dict]:
    with open(examples_path) as f:
        return json.load(f)


def format_schema_as_text(schema: dict) -> str:
    """Turns the schema.json into a compact DDL-like text block for the prompt."""
    lines = []

    for table_name, table_def in schema["tables"].items():
        cols = ", ".join(
            f"{col} {dtype}"
            for col, dtype in table_def["columns"].items()
        )
        lines.append(f"{table_name}({cols})")

    return "\n".join(lines)


def format_examples_as_text(examples: list[dict]) -> str:
    blocks = []

    for ex in examples:
        blocks.append(
            f'Q: "{ex["question"]}"\nA: {ex["sql"]}'
        )

    return "\n\n".join(blocks)


def build_system_prompt(
    schema: dict | None = None,
    examples: list[dict] | None = None,
) -> str:

    schema = schema or load_schema()
    examples = examples if examples is not None else load_examples()

    schema_text = format_schema_as_text(schema)
    examples_text = format_examples_as_text(examples)

    return f"""You are a SQL generation assistant for a {schema.get("dialect", "sqlite")} database.

Only generate SELECT statements.
Never generate INSERT, UPDATE, DELETE, DROP, ALTER, or TRUNCATE.

Schema:
{schema_text}

Rules:
- Always use table aliases.
- Always include LIMIT 1000 unless the user asks for a specific smaller number.
- Return ONLY the SQL query. No explanation, no markdown formatting, no backticks.
- If the question cannot be answered with this schema, return exactly: -- UNSUPPORTED_QUERY
- If the question is genuinely ambiguous, make a reasonable default choice.

Examples:
{examples_text}
"""


def build_user_message(
    question: str,
    conversation_context: list[str] | None = None
) -> str:

    if not conversation_context:
        return question

    context_block = "\n".join(
        f"- {q}" for q in conversation_context[-5:]
    )

    return (
        f"Previous questions in this conversation "
        f"(for context only):\n{context_block}\n\n"
        f"New question: {question}"
    )


if __name__ == "__main__":
    prompt = build_system_prompt()

    print(prompt)

    print("\n--- user message example ---")

    print(
        build_user_message(
            "Now break that down by region",
            ["Show me last month's revenue"]
        )
    )