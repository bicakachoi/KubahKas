"""Repository kategori transaksi pemasukan dan pengeluaran."""

from __future__ import annotations

from typing import Any

from app.core.database import Database
from app.core.sql_loader import SqlLoader


class CategoryModel:
    def __init__(self, db: Database, sql: SqlLoader) -> None:
        self._db = db
        self._sql = sql

    def all_active(self) -> list[dict[str, Any]]:
        return self._db.fetch_all(self._sql.load("master/categories_active"))
