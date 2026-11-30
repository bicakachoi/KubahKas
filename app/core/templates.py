"""Konfigurasi mesin template Jinja2 dan filter pemformatan."""

from __future__ import annotations

from fastapi.templating import Jinja2Templates

from app.config.settings import get_settings


def format_idr(amount: int | float | None) -> str:
    """Memformat integer Rupiah dengan pemisah titik ribuan."""
    value = int(amount or 0)
    prefix = "-Rp " if value < 0 else "Rp "
    formatted = f"{abs(value):,}".replace(",", ".")
    return f"{prefix}{formatted}"


def create_templates() -> Jinja2Templates:
    """Membangun instance Jinja2Templates dengan autoescape aktif."""
    settings = get_settings()
    templates = Jinja2Templates(directory=str(settings.views_dir))
    templates.env.autoescape = True
    templates.env.filters["idr"] = format_idr
    return templates


templates = create_templates()
