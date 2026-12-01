"""Repository transaksi buku besar masjid."""

from __future__ import annotations

from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class TransactionModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def insert(self, data: dict[str, Any]) -> int:
        return self._db.execute(self._sql.load("transactions/insert"), data)

    def find_by_id(self, tx_id: int) -> dict[str, Any] | None:
        return self._db.fetch_one(self._sql.load("transactions/find_by_id"), {"id": tx_id})

    def list_filtered(self, filters: dict[str, Any] | None = None, limit: int = 100) -> list[dict[str, Any]]:
        f = filters or {}
        tx_type = str(f.get("tx_type") or "")
        fund_id = int(f.get("fund_id") or 0)
        status = str(f.get("status") or "")
        date_from = str(f.get("date_from") or "").strip() or None
        date_to = str(f.get("date_to") or "").strip() or None

        return self._db.fetch_all(
            self._sql.load("transactions/list_filtered"),
            {
                "all_types": 1 if tx_type == "" else 0,
                "tx_type": tx_type,
                "all_funds": 1 if fund_id <= 0 else 0,
                "fund_id": fund_id,
                "all_statuses": 1 if status == "" else 0,
                "status": status,
                "all_date_from": 1 if date_from is None else 0,
                "date_from": date_from,
                "all_date_to": 1 if date_to is None else 0,
                "date_to": date_to,
                "limit_rows": max(1, min(500, int(limit))),
            },
        )

    def list_pending(self) -> list[dict[str, Any]]:
        return self._db.fetch_all(self._sql.load("transactions/list_pending"))

    def update_status(
        self,
        tx_id: int,
        status: str,
        approved_by: int | None,
        approved_at: str | None,
        rejection_reason: str | None,
    ) -> None:
        self._db.execute(
            self._sql.load("transactions/update_status"),
            {
                "id": tx_id,
                "status": status,
                "approved_by": approved_by,
                "approved_at": approved_at,
                "rejection_reason": rejection_reason,
            },
        )

    def count_by_number_prefix(self, prefix: str) -> int:
        row = self._db.fetch_one(
            self._sql.load("transactions/count_by_date_prefix"),
            {"prefix": f"{prefix}%"},
        )
        return int((row or {}).get("total_count", 0))
