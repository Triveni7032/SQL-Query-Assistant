"""
llm_client.py
Wraps calls to the Anthropic API for SQL generation:
retries, response parsing, and the UNSUPPORTED_QUERY sentinel.

Requires:
    pip install anthropic

Requires environment variable:
    ANTHROPIC_API_KEY
"""

import os
import re
import time

import anthropic


MODEL = "claude-sonnet-4-6"
MAX_RETRIES = 3
BASE_BACKOFF_SECONDS = 1.5

UNSUPPORTED_SENTINEL = "-- UNSUPPORTED_QUERY"


class LLMClientError(Exception):
    pass


class UnsupportedQueryError(Exception):
    """Raised when the model determines the question can't be answered with this schema."""
    pass


def _strip_markdown_fences(text: str) -> str:
    """Remove markdown code fences if the model returns SQL inside ```sql ... ```."""

    text = text.strip()

    fence_pattern = r"^```(?:sql)?\s*\n?(.*?)\n?```$"

    match = re.match(
        fence_pattern,
        text,
        flags=re.DOTALL
    )

    if match:
        return match.group(1).strip()

    return text


def generate_sql(
    system_prompt: str,
    user_message: str,
    client: anthropic.Anthropic | None = None,
) -> str:
    """
    Calls the LLM and returns cleaned SQL text.

    Raises UnsupportedQueryError if the model can't answer with this schema.
    Retries transient API failures with exponential backoff.
    """

    client = client or anthropic.Anthropic(
        api_key=os.environ.get("ANTHROPIC_API_KEY")
    )

    last_error: Exception | None = None

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            response = client.messages.create(
                model=MODEL,
                max_tokens=500,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
            )

            raw_text = "".join(
                block.text
                for block in response.content
                if getattr(block, "type", None) == "text"
            )

            cleaned = _strip_markdown_fences(raw_text)

            if cleaned.strip().startswith(UNSUPPORTED_SENTINEL):
                raise UnsupportedQueryError(
                    "The model determined this question can't be answered "
                    "with the current schema."
                )

            return cleaned

        except UnsupportedQueryError:
            raise

        except Exception as exc:
            last_error = exc

            if attempt < MAX_RETRIES:
                time.sleep(
                    BASE_BACKOFF_SECONDS * (2 ** (attempt - 1))
                )

            continue

    raise LLMClientError(
        f"LLM call failed after {MAX_RETRIES} attempts: {last_error}"
    )


if __name__ == "__main__":

    from prompt_builder import (
        build_system_prompt,
        build_user_message
    )

    system_prompt = build_system_prompt()

    user_msg = build_user_message(
        "Show me the top 5 customers by revenue"
    )

    sql = generate_sql(
        system_prompt,
        user_msg
    )

    print(sql)