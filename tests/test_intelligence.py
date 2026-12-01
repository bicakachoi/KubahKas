from __future__ import annotations

from app.config.settings import Settings
from app.services.fund_calculator_service import FundCalculatorService
from app.services.ledger_service import LedgerService
from app.services.report_export_service import ReportExportService


class FakeTxRepo:
    def __init__(self, rows: list[dict]) -> None:
        self._rows = rows

    def list_filtered(self, filters: dict, limit: int = 100) -> list[dict]:
        return self._rows


class FakeReportRepo:
    def friday_bulletin(self, date_from: str, date_to: str) -> list[dict]:
        return [
            {"tx_number": "IN-2026-001", "tx_type": "income", "amount_idr": 1_500_000},
            {"tx_number": "OUT-2026-001", "tx_type": "expense", "amount_idr": 300_000},
        ]

    def monthly_cashflow(self, date_from: str, date_to: str) -> list[dict]:
        return [
            {"period_ym": "2026-11", "total_income": 2_000_000, "total_expense": 866_000},
        ]


class FakeFundRepo:
    def all_with_balances(self) -> list[dict]:
        return [{"id": 1, "name": "Operasional", "current_balance": 4_000_000, "is_restricted": 0}]


class FakeAccountRepo:
    def all_with_balances(self) -> list[dict]:
        return [{"id": 1, "name": "Brankas", "ledger_balance": 4_000_000}]


class FakeCalc:
    def get_fund_overview(self) -> dict:
        return {"funds": [{"id": 1, "name": "Operasional", "current_balance": 4_000_000}], "total_balance": 4_000_000}


def test_bulletin_sha256_integrity_seal_is_deterministic() -> None:
    svc = ReportExportService(
        FakeReportRepo(),  # type: ignore[arg-type]
        FakeTxRepo([]),  # type: ignore[arg-type]
        FakeCalc(),  # type: ignore[arg-type]
    )
    b1 = svc.get_friday_bulletin("2026-11-24", "2026-12-01")
    b2 = svc.get_friday_bulletin("2026-11-24", "2026-12-01")
    assert len(b1["integrity_hash"]) == 16
    assert b1["integrity_hash"] == b2["integrity_hash"]


def test_cash_runway_calculation() -> None:
    svc = ReportExportService(
        FakeReportRepo(),  # type: ignore[arg-type]
        FakeTxRepo([]),  # type: ignore[arg-type]
        FakeCalc(),  # type: ignore[arg-type]
    )
    intel = svc.get_financial_intelligence(4_000_000, "2026-12-01", "2026-09-02")
    assert intel["avg_weekly_burn"] == 200_000
    assert intel["runway_weeks"] == 20.0


def test_duplicate_and_split_anomaly_guard() -> None:
    existing = [
        {"tx_number": "OUT-20261201-0001", "amount_idr": 1_200_000, "status": "posted"},
    ]
    svc = LedgerService(
        None,  # type: ignore[arg-type]
        FakeTxRepo(existing),  # type: ignore[arg-type]
        FakeAccountRepo(),  # type: ignore[arg-type]
        None,  # type: ignore[arg-type]
        FundCalculatorService(FakeFundRepo(), FakeAccountRepo()),  # type: ignore[arg-type]
        None,  # type: ignore[arg-type]
        Settings(),
    )
    res = svc.check_anomaly("expense", 1, "2026-12-01", 1_200_000)
    assert res["duplicate_warning"] is True
    assert res["duplicate_ref"] == "OUT-20261201-0001"
    assert res["split_warning"] is True
    assert res["daily_total"] == 2_400_000
