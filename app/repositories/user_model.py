"""Repository data pengguna KubahKas."""

from __future__ import annotations

from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class UserModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def find_by_email(self, email: str) -> dict[str, Any] | None:
        return self._db.fetch_one(self._sql.load("auth/find_user_by_email"), {"email": email})

    def find_by_id(self, user_id: int) -> dict[str, Any] | None:
        return self._db.fetch_one(self._sql.load("auth/find_user_by_id"), {"id": user_id})
