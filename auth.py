"""
auth.py
Simple API-key based authentication + role lookup.

This is a fresher-appropriate stand-in for full OAuth2.
"""

from dataclasses import dataclass


@dataclass
class User:
    username: str
    role: str


# Demo users for our project
_USERS = {
    "demo-key-123": User(
        username="demo_user",
        role="analyst"
    ),
    "admin-key-456": User(
        username="admin_user",
        role="admin"
    ),
}


# Which database tables each role can access
ROLE_TABLE_PERMISSIONS = {
    "analyst": {
        "customers",
        "orders",
        "order_items",
        "products",
    },
    "admin": {
        "customers",
        "orders",
        "order_items",
        "products",
    },
}


def get_current_user(api_key: str) -> User:
    """
    Validate an API key and return the corresponding user.

    Raises:
        ValueError: if the API key is invalid.
    """

    user = _USERS.get(api_key)

    if user is None:
        raise ValueError("Invalid API key")

    return user


def get_allowed_tables_for_role(role: str) -> set[str]:
    """
    Return the database tables that the given role is allowed to access.
    """

    return ROLE_TABLE_PERMISSIONS.get(
        role,
        set()
    )