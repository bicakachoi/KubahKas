"""Pengujian unit untuk ReconciliationService dan ReportExportService."""

from __future__ import annotations

from contextlib import contextmanager

import pytest

from app.schemas.reconciliation import PeriodLockInput
from app.services.fund_calculator_service import DomainError
from app.services.reconciliation_service import ReconciliationService
from app.services.report_export_service import ReportExportService


class FakeDb:
    @contextmanager
    def transaction(self):
        yield None


class FakePeriodLocks:
    def __init__(self) -> None:
        self.inserted: list[dict] = []

    def summarize_period(self, start_date: str, end_date: str):
        return [
            {"fund_id": 1, "fund_code": "OPR", "fund_name": "Operasional", "opening_balance": 1_000_000, "total_in": 500_000, "total_out": 200_000},
        ]

    def all_locks(self):
        return []

    def insert_lock(self, data: dict) -> int:
        self.inserted.append(data)
        return len(self.inserted)


class FakeAccounts:
    def all_with_balances(self):
        return [
            {"id": 1, "name": "Brankas", "account_type": "cash", "ledger_balance": 800_000},
            {"id": 2, "name": "Bank Syariah", "account_type": "bank", "ledger_balance": 500_000},
        ]


class FakeAudit:
    def log(self, *args, **kwargs) -> None:
        return None


class FakeReports:
    def friday_bulletin(self, date_from: str, date_to: str):
        return []

    def monthly_cashflow(self, date_from: str, date_to: str):
        return []

    def public_summary(self, week_start: str, week_end: str):
        return {"weekly_income": 0, "weekly_expense": 0}


class FakeTransactions:
    def list_filtered(self, filters, limit=500):
        return [
            {
                "tx_number": "KM-202611-0001",
                "tx_date": "2026-11-27",
                "tx_type": "income",
                "fund_name": "Dana Operasional",
                "account_name": "Brankas Tunai",
                "target_account_name": None,
                "category_name": "Infaq Jumat",
                "amount_idr": 1_500_000,
                "status": "posted",
                "description": "Kotak amal Jumat",
                "created_by_name": "Sekretaris Takmir",
            }
        ]


class FakeCalculator:
    def get_fund_overview(self):
        return {"funds": [], "total_balance": 0}


def test_only_chairman_can_lock_period() -> None:
    svc = ReconciliationService(FakeDb(), FakePeriodLocks(), FakeAccounts(), FakeAudit())
    payload = PeriodLockInput(
        period_ym="2026-11",
        physical_cash_counted=800_000,
        bank_statement_balance=500_000,
    )

    with pytest.raises(DomainError, match="Ketua Takmir"):
        svc.lock_period(payload, {"id": 2, "role": "secretary"})


def test_lock_period_computes_discrepancy() -> None:
    locks = FakePeriodLocks()
    svc = ReconciliationService(FakeDb(), locks, FakeAccounts(), FakeAudit())
    payload = PeriodLockInput(
        period_ym="2026-11",
        physical_cash_counted=790_000,
        bank_statement_balance=500_000,
        notes="Selisih uang koin Rp10.000",
    )

    discrepancy = svc.lock_period(payload, {"id": 1, "role": "chairman"})
    assert discrepancy == -10_000
    assert locks.inserted[0]["closing_balance"] == 1_300_000


def test_csv_export_contains_utf8_bom() -> None:
    report_svc = ReportExportService(FakeReports(), FakeTransactions(), FakeCalculator())
    csv_bytes = report_svc.build_csv("2026-11-01", "2026-11-30")

    assert csv_bytes.startswith(b"\xef\xbb\xbf")
    text = csv_bytes.decode("utf-8-sig")
    assert "KM-202611-0001" in text
    assert "Kotak amal Jumat" in text
