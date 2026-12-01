"""Layanan notifikasi stakeholder & pengelola feed perangkat."""

from __future__ import annotations

from typing import Any

from app.repositories.notification_model import NotificationModel


class NotificationService:
    def __init__(self, notifications: NotificationModel) -> None:
        self._notifications = notifications

    def notify_role(
        self,
        role: str,
        event_code: str,
        title: str,
        body: str,
        *,
        target_url: str = "/",
        severity: str = "info",
    ) -> int:
        return self._notifications.insert(
            recipient_user_id=None,
            recipient_role=role,
            event_code=event_code,
            title=title,
            body=body,
            target_url=target_url,
            severity=severity,
        )

    def notify_user(
        self,
        user_id: int,
        event_code: str,
        title: str,
        body: str,
        *,
        target_url: str = "/",
        severity: str = "info",
    ) -> int:
        return self._notifications.insert(
            recipient_user_id=user_id,
            recipient_role=None,
            event_code=event_code,
            title=title,
            body=body,
            target_url=target_url,
            severity=severity,
        )

    def feed_for_user(self, user: dict[str, Any], limit: int = 30) -> dict[str, Any]:
        rows = self._notifications.list_for_user(int(user["id"]), str(user["role"]), limit=limit)
        unread_count = 0
        latest_id = 0
        for row in rows:
            rid = int(row["id"])
            if rid > latest_id:
                latest_id = rid
            if not int(row.get("is_read") or 0):
                unread_count += 1
            if row.get("created_at") is not None:
                row["created_at"] = str(row["created_at"])
        return {
            "items": rows,
            "unread_count": unread_count,
            "latest_id": latest_id,
        }

    def mark_read(self, notif_id: int, user: dict[str, Any]) -> None:
        self._notifications.mark_read(notif_id, int(user["id"]), str(user["role"]))

    def mark_all_read(self, user: dict[str, Any]) -> None:
        self._notifications.mark_all_read(int(user["id"]), str(user["role"]))
