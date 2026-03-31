"""Session management for OAuth refresh token flow.

This module manages user sessions backed by an in-process store
(simulating Redis) for the purposes of the ops-pilot sandbox demo.
"""

from __future__ import annotations

from typing import Optional

# Simulates a Redis store — reset between test runs via clear_store()
_session_store: dict[str, str] = {}


def clear_store() -> None:
    """Reset the session store (test helper)."""
    _session_store.clear()


def seed_store(user_id: str, token: str) -> None:
    """Pre-populate the store with a session token (test helper)."""
    _session_store[f"session:{user_id}"] = token


class SessionManager:
    """Manages a single user's session token.

    Load via the class method SessionManager.load() — do not construct
    directly outside of tests.
    """

    def __init__(self, token: str, user_id: str) -> None:
        self.current_token = token
        self.user_id = user_id

    @classmethod
    def load(cls, user_id: str) -> "SessionManager":
        """Load a session from the store.

        Raises ValueError when the session is missing.
        """
        raw = _session_store.get(f"session:{user_id}")
        if raw is None:
            raise ValueError(f"Session not found for user {user_id}")
        return cls(token=raw, user_id=user_id)

    def rotate_token(self, token: str) -> str:
        """Rotate the session token and persist it."""
        new_token = f"rotated_{token}_{self.user_id}"
        _session_store[f"session:{self.user_id}"] = new_token
        self.current_token = new_token
        return new_token

    def invalidate(self) -> None:
        """Remove this session from the store."""
        key = f"session:{self.user_id}"
        if key not in _session_store:
            raise ValueError(f"Session not found for user {self.user_id}")
        _session_store.pop(key)
        self.current_token = ""