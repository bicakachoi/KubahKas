"""Pemuat kueri SQL murni dari direktori database/queries/."""

from __future__ import annotations

import re
from pathlib import Path


_KEY_PATTERN = re.compile(r"^[a-z0-9_]+/[a-z0-9_]+$", re.IGNORECASE)


class SqlLoader:
    """Membaca berkas .sql terpisah dengan validasi path dan cache memori."""

    def __init__(self, queries_dir: Path) -> None:
        resolved = queries_dir.resolve()
        if not resolved.is_dir():
            raise RuntimeError(f"Direktori kueri SQL tidak ditemukan: {queries_dir}")
        self._queries_dir = resolved
        self._cache: dict[str, str] = {}

    def load(self, key: str) -> str:
        """Memuat isi berkas .sql berdasarkan kunci '<folder>/<nama>'."""
        if key in self._cache:
            return self._cache[key]

        if not _KEY_PATTERN.match(key):
            raise ValueError(f"Kunci kueri SQL tidak valid: {key}")

        candidate = (self._queries_dir / f"{key}.sql").resolve()
        if not candidate.is_relative_to(self._queries_dir) or not candidate.is_file():
            raise FileNotFoundError(f"Berkas kueri SQL tidak ditemukan: {key}")

        sql = candidate.read_text(encoding="utf-8-sig")
        self._cache[key] = sql
        return sql
