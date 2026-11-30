"""Repository kueri laporan keuangan mingguan, bulanan, dan papan publik."""

from __future__ import annotations

from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class ReportModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def friday_bulletin(self, date_from: str, date_to: str) -> list[dict[str, Any]]:
        return self._db.fetch_all(
            self._sql.load("reports/friday_bulletin"),
            {"date_from": date_from, "date_to": date_to},
        )

    def monthly_cashflow(self, date_from: str, date_to: str) -> list[dict[str, Any]]:
        return self._db.fetch_all(
            self._sql.load("reports/monthly_cashflow"),
            {"date_from": date_from, "date_to": date_to},
        )

    def public_summary(self, week_start: str, week_end: str) -> dict[str, Any]:
        row = self._db.fetch_one(
            self._sql.load("reports/public_summary"),
            {
                "week_start_in": week_start,
                "week_end_in": week_end,
                "week_start_out": week_start,
                "week_end_out": week_end,
            },
        )
        return row or {"weekly_income": 0, "weekly_expense": 0}
