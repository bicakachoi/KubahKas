"""Repository log audit aktivitas keuangan."""

from __future__ import annotations

import json
from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class AuditModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def insert(
        self,
        actor_id: int | None,
        action: str,
        entity_table: str,
        entity_id: int,
        before: dict[str, Any] | None,
        after: dict[str, Any] | None,
        ip_address: str,
    ) -> None:
        self._db.execute(
            self._sql.load("audit/insert"),
            {
                "actor_id": actor_id,
                "action": action,
                "entity_table": entity_table,
                "entity_id": entity_id,
                "payload_before": json.dumps(before, ensure_ascii=False, default=str) if before is not None else None,
                "payload_after": json.dumps(after, ensure_ascii=False, default=str) if after is not None else None,
                "ip_address": ip_address,
            },
        )

    def list_recent(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._db.fetch_all(
            self._sql.load("audit/list_recent"),
            {"limit_rows": max(1, min(200, int(limit)))},
        )
