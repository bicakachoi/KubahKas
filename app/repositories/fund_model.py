"""Repository data kantong dana masjid."""

from __future__ import annotations

from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class FundModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def all_with_balances(self) -> list[dict[str, Any]]:
        return self._db.fetch_all(self._sql.load("calculations/fund_balances"))

    def find_balance_by_id(self, fund_id: int) -> dict[str, Any] | None:
        return self._db.fetch_one(
            self._sql.load("calculations/fund_balance_by_id"),
            {"fund_id": fund_id},
        )
