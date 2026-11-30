"""Repository penguncian periode tutup buku bulanan."""

from __future__ import annotations

from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class PeriodLockModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def is_period_locked(self, period_ym: str, fund_id: int) -> bool:
        row = self._db.fetch_one(
            self._sql.load("calculations/period_lock_check"),
            {"period_ym": period_ym, "fund_id": fund_id},
        )
        return int((row or {}).get("lock_count", 0)) > 0

    def summarize_period(self, start_date: str, end_date: str) -> list[dict[str, Any]]:
        return self._db.fetch_all(
            self._sql.load("calculations/period_summary"),
            {
                "start_date_open": start_date,
                "start_date_open2": start_date,
                "start_date_in": start_date,
                "end_date_in": end_date,
                "start_date_out": start_date,
                "end_date_out": end_date,
            },
        )

    def insert_lock(self, data: dict[str, Any]) -> int:
        return self._db.execute(self._sql.load("calculations/period_lock_insert"), data)

    def all_locks(self) -> list[dict[str, Any]]:
        return self._db.fetch_all(self._sql.load("calculations/period_locks_list"))
