from __future__ import annotations

from app.services.notification_service import NotificationService


class FakeNotificationModel:
    def __init__(self) -> None:
        self.rows: list[dict] = []
        self._next_id = 1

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
        nid = self._next_id
        self._next_id += 1
        self.rows.append(
            {
                "id": nid,
                "recipient_user_id": recipient_user_id,
                "recipient_role": recipient_role,
                "event_code": event_code,
                "title": title,
                "body": body,
                "target_url": target_url,
                "severity": severity,
                "is_read": 0,
                "created_at": "2026-12-01 10:50:00",
            }
        )
        return nid

    def list_for_user(self, user_id: int, role: str, limit: int = 30) -> list[dict]:
        matched = [
            r
            for r in self.rows
            if r["recipient_user_id"] == user_id
            or (r["recipient_user_id"] is None and r["recipient_role"] == role)
        ]
        return list(reversed(matched))[:limit]

    def mark_read(self, notif_id: int, user_id: int, role: str) -> None:
        for r in self.rows:
            if r["id"] == notif_id and (
                r["recipient_user_id"] == user_id
                or (r["recipient_user_id"] is None and r["recipient_role"] == role)
            ):
                r["is_read"] = 1

    def mark_all_read(self, user_id: int, role: str) -> None:
        for r in self.rows:
            if r["recipient_user_id"] == user_id or (
                r["recipient_user_id"] is None and r["recipient_role"] == role
            ):
                r["is_read"] = 1


def test_role_and_user_notification_feed_and_read_state() -> None:
    svc = NotificationService(FakeNotificationModel())  # type: ignore[arg-type]
    svc.notify_role("chairman", "TX_PENDING_APPROVAL", "Approval", "Butuh persetujuan", target_url="/transactions")
    svc.notify_user(2, "TX_APPROVED", "Disetujui", "Pengajuan disetujui", target_url="/transactions")

    chairman = {"id": 1, "role": "chairman"}
    secretary = {"id": 2, "role": "secretary"}

    c_feed = svc.feed_for_user(chairman)
    s_feed = svc.feed_for_user(secretary)

    assert c_feed["unread_count"] == 1
    assert c_feed["items"][0]["event_code"] == "TX_PENDING_APPROVAL"
    assert s_feed["unread_count"] == 1
    assert s_feed["items"][0]["event_code"] == "TX_APPROVED"

    svc.mark_all_read(chairman)
    assert svc.feed_for_user(chairman)["unread_count"] == 0
