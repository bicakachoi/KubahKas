"""Pengujian unit untuk FundCalculatorService."""

from __future__ import annotations

import pytest

from app.services.fund_calculator_service import DomainError, FundCalculatorService


class FakeFundModel:
    def __init__(self, funds):
        self._funds = funds

    def all_with_balances(self):
        return self._funds

    def find_balance_by_id(self, fund_id: int):
        for item in self._funds:
            if item["id"] == fund_id:
                return item
        return None


class FakeAccountModel:
    def all_with_balances(self):
        return []


def test_fund_overview_totals_and_progress() -> None:
    funds = [
        {"id": 1, "name": "Dana Operasional", "is_restricted": 0, "target_amount": 0, "current_balance": 1_500_000, "total_in": 2_000_000, "total_out": 500_000},
        {"id": 2, "name": "Dana Pembangunan", "is_restricted": 1, "target_amount": 10_000_000, "current_balance": 5_000_000, "total_in": 5_000_000, "total_out": 0},
    ]
    service = FundCalculatorService(FakeFundModel(funds), FakeAccountModel())
    overview = service.get_fund_overview()

    assert overview["total_balance"] == 6_500_000
    assert overview["funds"][0]["progress_percent"] is None
    assert overview["funds"][1]["progress_percent"] == 50


def test_restricted_fund_blocks_overdraft() -> None:
    funds = [
        {"id": 2, "name": "Dana Pembangunan", "is_restricted": 1, "target_amount": 0, "current_balance": 400_000},
    ]
    service = FundCalculatorService(FakeFundModel(funds), FakeAccountModel())

    with pytest.raises(DomainError, match="tidak mencukupi"):
        service.assert_sufficient_fund_balance(2, 500_000)


def test_unrestricted_fund_allows_expense_above_balance() -> None:
    funds = [
        {"id": 1, "name": "Dana Operasional", "is_restricted": 0, "target_amount": 0, "current_balance": 100_000},
    ]
    service = FundCalculatorService(FakeFundModel(funds), FakeAccountModel())
    service.assert_sufficient_fund_balance(1, 300_000)
