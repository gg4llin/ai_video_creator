"""Authentication scaffold for the dashboard.

In production this would integrate with a database and secure password
management. For the local scaffold an in-memory store keeps things simple.
"""

from __future__ import annotations

import hashlib
from typing import Dict, Optional

from core.models import User, UserPreferences
from __init__ import logger


class InMemoryAuthService:
    """Minimal user store with salted hashing suitable for local dev only."""

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}
        self._salt = "local-dev-salt"

    def _hash_password(self, password: str) -> str:
        payload = f"{self._salt}:{password}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def register(self, username: str, email: str, password: str) -> User:
        if username in self._users:
            raise ValueError("Username already exists")
        user = User(
            username=username,
            email=email,
            hashed_password=self._hash_password(password),
            preferences=UserPreferences(),
        )
        self._users[username] = user
        logger.info("AuthService: registered %s", username)
        return user

    def authenticate(self, username: str, password: str) -> Optional[User]:
        user = self._users.get(username)
        if not user:
            return None
        if user.hashed_password != self._hash_password(password):
            return None
        return user

    def get_user(self, username: str) -> Optional[User]:
        return self._users.get(username)


auth_service = InMemoryAuthService()
