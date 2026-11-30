"""Manajemen koneksi PyMySQL dan transaksi atomik."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pymysql
from pymysql.cursors import DictCursor

from app.config.settings import Settings


class Database:
    """Wrapper koneksi PyMySQL dengan dukungan transaksi atomik thread-safe."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._local = threading.local()

    def _connect(self) -> pymysql.connections.Connection:
        return pymysql.connect(
            host=self._settings.db_host,
            port=self._settings.db_port,
            user=self._settings.db_user,
            password=self._settings.db_pass,
            database=self._settings.db_name,
            charset="utf8mb4",
            autocommit=False,
            cursorclass=DictCursor,
        )

    @contextmanager
    def transaction(self) -> Iterator[DictCursor]:
        """Membuka transaksi atomik atau memakai ulang transaksi aktif di thread ini."""
        active_conn = getattr(self._local, "conn", None)
        if active_conn is not None:
            with active_conn.cursor() as cursor:
                yield cursor
            return

        conn = self._connect()
        self._local.conn = conn
        try:
            with conn.cursor() as cursor:
                yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self._local.conn = None
            conn.close()

    def fetch_all(self, sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Menjalankan kueri baca dan mengembalikan seluruh baris."""
        active_conn = getattr(self._local, "conn", None)
        if active_conn is not None:
            with active_conn.cursor() as cursor:
                cursor.execute(sql, params or {})
                return list(cursor.fetchall())

        conn = self._connect()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params or {})
                rows = list(cursor.fetchall())
            conn.commit()
            return rows
        finally:
            conn.close()

    def fetch_one(self, sql: str, params: dict[str, Any] | None = None) -> dict[str, Any] | None:
        """Menjalankan kueri baca dan mengembalikan satu baris atau None."""
        active_conn = getattr(self._local, "conn", None)
        if active_conn is not None:
            with active_conn.cursor() as cursor:
                cursor.execute(sql, params or {})
                row = cursor.fetchone()
                return dict(row) if row is not None else None

        conn = self._connect()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params or {})
                row = cursor.fetchone()
            conn.commit()
            return dict(row) if row is not None else None
        finally:
            conn.close()

    def execute(self, sql: str, params: dict[str, Any] | None = None) -> int:
        """Menjalankan perintah INSERT/UPDATE dan mengembalikan lastrowid."""
        with self.transaction() as cursor:
            cursor.execute(sql, params or {})
            return int(cursor.lastrowid or 0)
