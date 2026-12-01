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

    def paginate(
        self,
        q: str = "",
        category: str = "",
        page: int = 1,
        per_page: int = 15,
    ) -> dict[str, Any]:
        safe_per_page = max(5, min(50, int(per_page)))
        total = self._audits.count_filtered(q=q, category=category)
        total_pages = max(1, (total + safe_per_page - 1) // safe_per_page)
        safe_page = max(1, min(total_pages, int(page)))
        offset = (safe_page - 1) * safe_per_page
        items = self._audits.list_paginated(
            q=q,
            category=category,
            limit=safe_per_page,
            offset=offset,
        )
        return {
            "items": items,
            "total": total,
            "page": safe_page,
            "per_page": safe_per_page,
            "total_pages": total_pages,
        }
