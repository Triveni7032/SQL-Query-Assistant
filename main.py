"""
main.py

FastAPI backend for the Natural Language to SQL Assistant.

Run:
    pip install fastapi uvicorn

Then:
    uvicorn main:app --reload
"""

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from auth import (
    get_allowed_tables_for_role,
    get_current_user,
)
from pipeline import ask


app = FastAPI(
    title="NL-to-SQL Assistant API",
    description=(
        "Ask questions in plain English, "
        "get safe, read-only SQL results back."
    ),
)


class AskRequest(BaseModel):
    question: str
    conversation_context: list[str] | None = None


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.post("/ask")
def ask_question(
    request: AskRequest,
    x_api_key: str = Header(...)
):
    """
    Receive a natural-language question,
    authenticate the user,
    run the Text-to-SQL pipeline,
    and return the result.
    """

    # Authenticate user
    try:

        user = get_current_user(
            x_api_key
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=401,
            detail=str(exc)
        )

    # Get tables allowed for the user's role
    allowed_tables = get_allowed_tables_for_role(
        user.role
    )

    # Run the complete pipeline
    result = ask(
        question=request.question,
        allowed_tables=allowed_tables,
        conversation_context=request.conversation_context,
    )

    return {
        "user": user.username,
        "role": user.role,
        **result,
    }