"""Pengaturan terpusat aplikasi berbasis Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Konfigurasi runtime aplikasi dan basis data."""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "local"
    app_name: str = "KubahKas"
    session_secret: str = "dev-kubahkas-change-in-production-32bytes"
    timezone: str = "Asia/Jakarta"
    mosque_name: str = "Masjid Al-Ikhlas"
    mosque_address: str = "Jl. Kubah Utama No. 1"
    approval_threshold_idr: int = 2_000_000
    upload_max_bytes: int = 2_097_152

    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_name: str = "kubahkas"
    db_user: str = "root"
    db_pass: str = ""

    @property
    def models_schema_dir(self) -> Path:
        return BASE_DIR / "model"

    @property
    def queries_dir(self) -> Path:
        return BASE_DIR / "database" / "queries"

    @property
    def views_dir(self) -> Path:
        return BASE_DIR / "view"

    @property
    def static_dir(self) -> Path:
        return BASE_DIR / "public"

    @property
    def receipt_storage_path(self) -> Path:
        return BASE_DIR / "storage" / "receipts"

    @property
    def log_storage_path(self) -> Path:
        return BASE_DIR / "storage" / "logs"

    @property
    def assets_storage_path(self) -> Path:
        return BASE_DIR / "storage" / "assets"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Mengembalikan instance Settings tunggal yang di-cache."""
    return Settings()
