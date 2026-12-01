"""Repository notifikasi terpadu untuk setiap stakeholder KubahKas."""

from __future__ import annotations

from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class NotificationModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def insert(
        self,
        *,
        recipient_user_id: int | None,
        recipient_role: str | None,
        event_code: str,
        title: str,
        body: str,
        target_url: str = "/",
        severity: str = "info",
    ) -> int:
        return self._db.execute(
            self._sql.load("notifications/insert"),
            {
                "recipient_user_id": recipient_user_id,
                "recipient_role": recipient_role,
                "event_code": event_code[:64],
                "title": title[:160],
                "body": body,
                "target_url": target_url[:255],
                "severity": severity if severity in ("info", "warning", "critical") else "info",
            },
        )

    def list_for_user(self, user_id: int, role: str, limit: int = 30) -> list[dict[str, Any]]:
        return self._db.fetch_all(
            self._sql.load("notifications/list_for_user"),
            {
                "user_id": user_id,
                "role": role,
                "limit_rows": max(1, min(100, int(limit))),
            },
        )

    def mark_read(self, notif_id: int, user_id: int, role: str) -> None:
        self._db.execute(
            self._sql.load("notifications/mark_read"),
            {"id": notif_id, "user_id": user_id, "role": role},
        )

    def mark_all_read(self, user_id: int, role: str) -> None:
        self._db.execute(
            self._sql.load("notifications/mark_all_read"),
            {"user_id": user_id, "role": role},
        )
