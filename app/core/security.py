"""Utilitas hashing kata sandi bcrypt dan token CSRF."""

from __future__ import annotations

import hmac
import secrets
from typing import Any

import bcrypt


def hash_password(raw_password: str) -> str:
    """Menghasilkan hash bcrypt dari kata sandi mentah."""
    return bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(raw_password: str, password_hash: str) -> bool:
    """Memverifikasi kecocokan kata sandi dengan hash bcrypt."""
    if not raw_password or not password_hash:
        return False
    try:
        return bcrypt.checkpw(raw_password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def get_csrf_token(session: dict[str, Any]) -> str:
    """Mengambil atau membuat token CSRF pada sesi aktif."""
    token = session.get("_csrf_token")
    if not isinstance(token, str) or not token:
        token = secrets.token_hex(32)
        session["_csrf_token"] = token
    return token


def verify_csrf_token(session: dict[str, Any], submitted: str | None) -> bool:
    """Membandingkan token CSRF kiriman klien dengan nilai sesi."""
    expected = session.get("_csrf_token")
    if not isinstance(expected, str) or not expected or not submitted:
        return False
    return hmac.compare_digest(expected, submitted)
