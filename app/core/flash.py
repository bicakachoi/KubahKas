"""Penyimpanan pesan umpan balik satu kali pakai berbasis sesi."""

from __future__ import annotations

from typing import Any


def set_flash(session: dict[str, Any], level: str, message: str) -> None:
    """Menambahkan pesan flash ke sesi pengguna."""
    bucket = session.setdefault("_flash_messages", {})
    if isinstance(bucket, dict):
        bucket[level] = message


def consume_flashes(session: dict[str, Any]) -> dict[str, str]:
    """Mengambil seluruh pesan flash lalu menghapusnya dari sesi."""
    messages = session.pop("_flash_messages", {})
    return dict(messages) if isinstance(messages, dict) else {}
