"""Repository data akun penyimpanan kas dan rekening."""

from __future__ import annotations

from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class AccountModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def all_with_balances(self) -> list[dict[str, Any]]:
        return self._db.fetch_all(self._sql.load("calculations/account_balances"))

    def adjust_cached_balance(self, account_id: int, delta_idr: int) -> None:
        self._db.execute(
            self._sql.load("calculations/account_update_cached"),
            {"account_id": account_id, "delta_idr": delta_idr},
        )
