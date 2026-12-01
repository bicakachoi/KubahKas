"""CLI runner migrasi skema DDL, data awal masjid, dan akun pengguna awal."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import bcrypt
import pymysql

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.config.settings import get_settings


def _split_sql_statements(sql_text: str) -> list[str]:
    """Memecah skrip SQL berdasar titik koma di akhir pernyataan."""
    lines = [
        line for line in sql_text.splitlines()
        if not line.lstrip().startswith("--")
    ]
    cleaned = "\n".join(lines)
    return [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]


def run_migration() -> None:
    """Menjalankan migrasi skema, seed, dan pembuatan user awal."""
    settings = get_settings()
    db_name = re.sub(r"[^a-zA-Z0-9_]", "", settings.db_name)

    conn = pymysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_pass,
        charset="utf8mb4",
        autocommit=True,
        cursorclass=pymysql.cursors.DictCursor,
    )

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cursor.execute(f"USE `{db_name}`")

            schema_files = sorted(settings.models_schema_dir.glob("*.sql"))
            for file_path in schema_files:
                for stmt in _split_sql_statements(file_path.read_text(encoding="utf-8-sig")):
                    cursor.execute(stmt)
                print(f"[SCHEMA] {file_path.name}")

            seed_files = sorted((ROOT_DIR / "database" / "seeds").glob("*.sql"))
            for file_path in seed_files:
                for stmt in _split_sql_statements(file_path.read_text(encoding="utf-8-sig")):
                    cursor.execute(stmt)
                print(f"[SEED]   {file_path.name}")

            cursor.execute("SELECT COUNT(*) AS cnt FROM users")
            user_count = int(cursor.fetchone()["cnt"])
            if user_count == 0:
                default_users = [
                    ("Ketua Takmir Masjid", "takmir@masjid.local", "TakmirKubah2026!", "chairman"),
                    ("Sekretaris Takmir", "sekretaris@masjid.local", "SekretarisKubah2026!", "secretary"),
                ]
                for full_name, email, raw_pw, role in default_users:
                    pw_hash = bcrypt.hashpw(raw_pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                    cursor.execute(
                        "INSERT INTO users (full_name, email, password_hash, role, is_active) "
                        "VALUES (%s, %s, %s, %s, 1)",
                        (full_name, email, pw_hash, role),
                    )
                print("[USER]   Akun awal Ketua Takmir & Sekretaris dibuat.")
    finally:
        conn.close()

    print("Migrasi KubahKas (Python) selesai.")


if __name__ == "__main__":
    run_migration()
