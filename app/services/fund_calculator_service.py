"""Layanan kalkulasi saldo kantong dana dan penegakan aturan dana terikat."""

from __future__ import annotations

from typing import Any

from app.repositories.account_model import AccountModel
from app.repositories.fund_model import FundModel


class DomainError(RuntimeError):
    """Galat aturan bisnis domain keuangan."""


class FundCalculatorService:
    def __init__(self, funds: FundModel, accounts: AccountModel) -> None:
        self._funds = funds
        self._accounts = accounts

    def get_fund_overview(self) -> dict[str, Any]:
        rows = self._funds.all_with_balances()
        total_balance = 0
        normalized: list[dict[str, Any]] = []

        for row in rows:
            item = dict(row)
            current = int(item.get("current_balance") or 0)
            target = int(item.get("target_amount") or 0)
            item["current_balance"] = current
            item["total_in"] = int(item.get("total_in") or 0)
            item["total_out"] = int(item.get("total_out") or 0)
            item["target_amount"] = target
            item["is_restricted"] = int(item.get("is_restricted") or 0) == 1
            item["progress_percent"] = min(100, round((current / target) * 100)) if target > 0 else None
            total_balance += current
            normalized.append(item)

        return {"funds": normalized, "total_balance": total_balance}

    def get_account_overview(self) -> list[dict[str, Any]]:
        return self._accounts.all_with_balances()

    def assert_sufficient_fund_balance(self, fund_id: int, expense_amount_idr: int) -> None:
        fund = self._funds.find_balance_by_id(fund_id)
        if fund is None:
            raise DomainError("Kantong dana tidak ditemukan.")

        is_restricted = int(fund.get("is_restricted") or 0) == 1
        current_balance = int(fund.get("current_balance") or 0)
        if is_restricted and expense_amount_idr > current_balance:
            formatted = f"{current_balance:,}".replace(",", ".")
            raise DomainError(
                f"Saldo {fund['name']} tidak mencukupi (tersedia Rp {formatted}). Dana terikat dilarang minus."
            )
