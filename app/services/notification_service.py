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

    def check_smart_reminders(
        self,
        user: dict[str, Any],
        funds: list[dict[str, Any]],
        locks: list[dict[str, Any]],
        today_date: Any,
    ) -> None:
        role = str(user.get("role") or "")
        recent = self._notifications.list_for_user(int(user["id"]), role, limit=40)
        recent_keys = {(str(r.get("event_code") or ""), str(r.get("title") or "")) for r in recent}

        first_of_month = today_date.replace(day=1)
        prev_month_end = first_of_month.fromordinal(first_of_month.toordinal() - 1)
        prev_ym = prev_month_end.strftime("%Y-%m")
        is_prev_locked = any(str(lk.get("period_ym") or "") == prev_ym for lk in locks)

        if role == "chairman" and today_date.day <= 10 and not is_prev_locked:
            title = f"Pengingat Tutup Buku {prev_ym}"
            if ("PERIOD_LOCK_REMINDER", title) not in recent_keys:
                self.notify_role(
                    "chairman",
                    "PERIOD_LOCK_REMINDER",
                    title,
                    f"Periode {prev_ym} masih berstatus OPEN. Lakukan rekonsiliasi dan kunci periode.",
                    target_url=f"/calculations?period={prev_ym}",
                    severity="warning",
                )

        if role == "secretary" and today_date.weekday() in (3, 4):
            week_tag = today_date.strftime("%Y-W%W")
            title = f"Pengingat Buletin Jumat ({week_tag})"
            if ("FRIDAY_BULLETIN_READY", title) not in recent_keys:
                self.notify_role(
                    "secretary",
                    "FRIDAY_BULLETIN_READY",
                    title,
                    "Siapkan dan cetak Buletin Keuangan Jumat untuk transparansi jamaah pekan ini.",
                    target_url="/reports",
                    severity="info",
                )

        if role == "secretary":
            for f in funds:
                bal = int(f.get("current_balance") or 0)
                if not f.get("is_restricted") and 0 < bal < 500_000:
                    title = f"Saldo Menipis: {f.get('name')}"
                    if ("FUND_LOW_BALANCE", title) not in recent_keys:
                        self.notify_role(
                            "secretary",
                            "FUND_LOW_BALANCE",
                            title,
                            f"Saldo tersisa Rp {bal:,} (di bawah Rp 500.000).".replace(",", "."),
                            target_url="/",
                            severity="warning",
                        )
