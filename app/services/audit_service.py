"""Layanan pencatatan jejak audit aktivitas keuangan."""

from __future__ import annotations

from typing import Any

from app.repositories.audit_model import AuditModel


class AuditService:
    def __init__(self, audits: AuditModel) -> None:
        self._audits = audits

    def log(
        self,
        actor_id: int | None,
        action: str,
        entity_table: str,
        entity_id: int,
        before: dict[str, Any] | None = None,
        after: dict[str, Any] | None = None,
        ip_address: str = "127.0.0.1",
    ) -> None:
        self._audits.insert(actor_id, action, entity_table, entity_id, before, after, ip_address)

    def recent(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._audits.list_recent(limit)
