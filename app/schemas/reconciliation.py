"""Skema validasi input rekonsiliasi dan penguncian periode tutup buku."""

from __future__ import annotations

import re

from pydantic import BaseModel, Field, field_validator


class PeriodLockInput(BaseModel):
    """Validasi form penguncian periode bulanan oleh Ketua Takmir."""

    period_ym: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    physical_cash_counted: int = Field(ge=0)
    bank_statement_balance: int = Field(ge=0)
    notes: str | None = Field(default=None, max_length=255)

    @field_validator("physical_cash_counted", "bank_statement_balance", mode="before")
    @classmethod
    def parse_non_negative_idr(cls, raw: object) -> int:
        if isinstance(raw, int):
            return raw
        if isinstance(raw, str):
            digits = re.sub(r"[^\d]", "", raw)
            return int(digits) if digits else 0
        raise ValueError("Nominal rekonsiliasi tidak valid.")

    @field_validator("notes", mode="before")
    @classmethod
    def clean_notes(cls, raw: object) -> str | None:
        if not isinstance(raw, str):
            return None
        cleaned = re.sub(r"\s+", " ", raw).strip()
        return cleaned[:255] if cleaned else None
