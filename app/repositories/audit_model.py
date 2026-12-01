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

    def list_paginated(
        self,
        q: str = "",
        category: str = "",
        limit: int = 15,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        clean_q = q.strip()
        clean_cat = category.strip()
        return self._db.fetch_all(
            self._sql.load("audit/list_paginated"),
            {
                "all_q": 1 if clean_q == "" else 0,
                "q_like": f"%{clean_q}%",
                "all_cat": 1 if clean_cat == "" else 0,
                "cat_like": f"{clean_cat}%",
                "limit_rows": max(1, min(100, int(limit))),
                "offset_rows": max(0, int(offset)),
            },
        )

    def count_filtered(self, q: str = "", category: str = "") -> int:
        clean_q = q.strip()
        clean_cat = category.strip()
        row = self._db.fetch_one(
            self._sql.load("audit/count_filtered"),
            {
                "all_q": 1 if clean_q == "" else 0,
                "q_like": f"%{clean_q}%",
                "all_cat": 1 if clean_cat == "" else 0,
                "cat_like": f"{clean_cat}%",
            },
        )
        return int(row["cnt"]) if row else 0
