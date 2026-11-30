"""Pengujian unit aturan bisnis LedgerService."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import date

import pytest

from app.config.settings import Settings
from app.schemas.transaction import TransactionInput
from app.services.fund_calculator_service import DomainError
from app.services.ledger_service import LedgerService, detect_receipt_extension


class FakeDb:
    @contextmanager
    def transaction(self):
        yield None


class FakeTransactions:
    def __init__(self) -> None:
        self.rows: dict[int, dict] = {}
        self.seq = 0

    def insert(self, data: dict) -> int:
        self.seq += 1
        row = dict(data)
        row["id"] = self.seq
        self.rows[self.seq] = row
        return self.seq

    def find_by_id(self, tx_id: int):
        return self.rows.get(tx_id)

    def update_status(self, tx_id: int, status: str, approved_by, approved_at, rejection_reason) -> None:
        self.rows[tx_id]["status"] = status
        self.rows[tx_id]["approved_by"] = approved_by
        self.rows[tx_id]["approved_at"] = approved_at

    def count_by_number_prefix(self, prefix: str) -> int:
        return sum(1 for row in self.rows.values() if row["tx_number"].startswith(prefix))


class FakeAccounts:
    def __init__(self) -> None:
        self.deltas: list[tuple[int, int]] = []

    def adjust_cached_balance(self, account_id: int, delta_idr: int) -> None:
        self.deltas.append((account_id, delta_idr))


class FakePeriodLocks:
    def __init__(self, locked_periods: set[str] | None = None) -> None:
        self.locked = locked_periods or set()

    def is_period_locked(self, period_ym: str, fund_id: int) -> bool:
        return period_ym in self.locked


class FakeCalculator:
    def assert_sufficient_fund_balance(self, fund_id: int, expense_amount_idr: int) -> None:
        return None


class FakeAudit:
    def __init__(self) -> None:
        self.events: list[str] = []

    def log(self, actor_id, action: str, entity_table: str, entity_id: int, before=None, after=None, ip_address="127.0.0.1") -> None:
        self.events.append(action)


def _make_service(locked: set[str] | None = None):
    tx_repo = FakeTransactions()
    acc_repo = FakeAccounts()
    audit = FakeAudit()
    svc = LedgerService(
        FakeDb(),
        tx_repo,
        acc_repo,
        FakePeriodLocks(locked),
        FakeCalculator(),
        audit,
        Settings(),
    )
    return svc, tx_repo, acc_repo, audit


def test_secretary_expense_above_threshold_needs_approval() -> None:
    svc, _, acc_repo, _ = _make_service()
    secretary = {"id": 2, "role": "secretary"}
    payload = TransactionInput(
        tx_date=date(2026, 11, 20),
        tx_type="expense",
        fund_id=1,
        account_id=1,
        category_id=7,
        amount_idr="2.500.000",
        description="Perbaikan sound system utama",
    )

    created = svc.record(payload, secretary)
    assert created["status"] == "pending_approval"
    assert acc_repo.deltas == []


def test_chairman_approves_pending_expense_updates_balance() -> None:
    svc, _, acc_repo, audit = _make_service()
    secretary = {"id": 2, "role": "secretary"}
    chairman = {"id": 1, "role": "chairman"}

    created = svc.record(
        TransactionInput(
            tx_date=date(2026, 11, 20),
            tx_type="expense",
            fund_id=1,
            account_id=1,
            category_id=7,
            amount_idr=3_000_000,
            description="Pengadaan karpet",
        ),
        secretary,
    )
    svc.approve(created["id"], chairman)

    assert acc_repo.deltas == [(1, -3_000_000)]
    assert "transaction.approve" in audit.events


def test_reverse_creates_negative_offset_and_restores_account() -> None:
    svc, tx_repo, acc_repo, _ = _make_service()
    secretary = {"id": 2, "role": "secretary"}

    created = svc.record(
        TransactionInput(
            tx_date=date(2026, 11, 21),
            tx_type="income",
            fund_id=1,
            account_id=1,
            category_id=1,
            amount_idr=750_000,
            description="Infaq Jumat",
        ),
        secretary,
    )
    rev = svc.reverse(created["id"], secretary, "Salah nominal")

    assert rev["amount_idr"] == -750_000
    assert rev["reversal_of_id"] == created["id"]
    assert tx_repo.rows[created["id"]]["status"] == "reversed"
    assert acc_repo.deltas == [(1, 750_000), (1, -750_000)]


def test_locked_period_rejects_new_transaction() -> None:
    svc, _, _, _ = _make_service(locked={"2026-10"})
    secretary = {"id": 2, "role": "secretary"}

    with pytest.raises(DomainError, match="sudah dikunci"):
        svc.record(
            TransactionInput(
                tx_date=date(2026, 10, 15),
                tx_type="income",
                fund_id=1,
                account_id=1,
                category_id=1,
                amount_idr=100_000,
                description="Tes bulan terkunci",
            ),
            secretary,
        )


def test_detect_receipt_extension_magic_bytes() -> None:
    assert detect_receipt_extension(b"\xff\xd8\xff\xe0abc") == "jpg"
    assert detect_receipt_extension(b"\x89PNG\r\n\x1a\nabc") == "png"
    assert detect_receipt_extension(b"%PDF-1.7") == "pdf"
    assert detect_receipt_extension(b"<?php echo 1; ?>") is None
