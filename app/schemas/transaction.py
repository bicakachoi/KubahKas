"""Skema validasi input mutasi transaksi keuangan."""

from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class TransactionInput(BaseModel):
    """Validasi form pencatatan transaksi kas masuk, keluar, dan transfer."""

    tx_date: date
    tx_type: Literal["income", "expense", "transfer"]
    fund_id: int = Field(gt=0)
    account_id: int = Field(gt=0)
    target_account_id: int | None = None
    category_id: int | None = None
    amount_idr: int = Field(gt=0)
    description: str = Field(min_length=1, max_length=255)

    @field_validator("amount_idr", mode="before")
    @classmethod
    def parse_rupiah_digits(cls, raw: object) -> int:
        if isinstance(raw, int):
            return raw
        if isinstance(raw, str):
            digits = re.sub(r"[^\d]", "", raw)
            if not digits:
                raise ValueError("Nominal wajib diisi.")
            return int(digits)
        raise ValueError("Nominal harus berupa angka Rupiah.")

    @field_validator("target_account_id", "category_id", mode="before")
    @classmethod
    def zero_to_none(cls, raw: object) -> int | None:
        if raw in (None, "", 0, "0"):
            return None
        return int(raw)

    @field_validator("description", mode="before")
    @classmethod
    def normalize_description(cls, raw: object) -> str:
        if not isinstance(raw, str):
            raise ValueError("Keterangan wajib berupa teks.")
        cleaned = re.sub(r"\s+", " ", raw).strip()
        if not cleaned:
            raise ValueError("Keterangan transaksi wajib diisi.")
        return cleaned[:255]
