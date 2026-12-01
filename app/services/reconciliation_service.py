"""Layanan rekonsiliasi saldo fisik vs sistem dan penguncian tutup buku bulanan."""

from __future__ import annotations

import calendar
from typing import Any

from app.core.database import Database
from app.repositories.account_model import AccountModel
from app.repositories.period_lock_model import PeriodLockModel
from app.schemas.reconciliation import PeriodLockInput
from app.services.audit_service import AuditService
from app.services.fund_calculator_service import DomainError
from app.services.notification_service import NotificationService


class ReconciliationService:
    def __init__(
        self,
        db: Database,
        period_locks: PeriodLockModel,
        accounts: AccountModel,
        audit: AuditService,
        notifications: NotificationService | None = None,
    ) -> None:
        self._db = db
        self._period_locks = period_locks
        self._accounts = accounts
        self._audit = audit
        self._notifications = notifications

    def preview_period(self, period_ym: str) -> dict[str, Any]:
        start_date, end_date = self._period_bounds(period_ym)
        summaries = self._period_locks.summarize_period(start_date, end_date)
        accounts = self._accounts.all_with_balances()
        locks = self._period_locks.all_locks()

        is_locked = any(lock["period_ym"] == period_ym for lock in locks)

        system_cash = 0
        system_bank_qris = 0
        for acc in accounts:
            bal = int(acc.get("ledger_balance") or 0)
            if acc["account_type"] == "cash":
                system_cash += bal
            else:
                system_bank_qris += bal

        normalized_summaries: list[dict[str, Any]] = []
        for row in summaries:
            item = dict(row)
            opening = int(item.get("opening_balance") or 0)
            total_in = int(item.get("total_in") or 0)
            total_out = int(item.get("total_out") or 0)
            item["opening_balance"] = opening
            item["total_in"] = total_in
            item["total_out"] = total_out
            item["closing_balance"] = opening + total_in - total_out
            normalized_summaries.append(item)

        return {
            "period_ym": period_ym,
            "is_locked": is_locked,
            "summaries": normalized_summaries,
            "accounts": accounts,
            "system_cash": system_cash,
            "system_bank_qris": system_bank_qris,
            "locks": locks,
        }

    def lock_period(
        self,
        payload: PeriodLockInput,
        chairman: dict[str, Any],
        ip_address: str = "127.0.0.1",
    ) -> int:
        if chairman["role"] != "chairman":
            raise DomainError("Hanya Ketua Takmir yang berwenang mengunci periode tutup buku.")

        preview = self.preview_period(payload.period_ym)
        if preview["is_locked"]:
            raise DomainError(f"Periode {payload.period_ym} sudah terkunci sebelumnya.")

        actual_total = payload.physical_cash_counted + payload.bank_statement_balance
        system_total = int(preview["system_cash"]) + int(preview["system_bank_qris"])
        discrepancy = actual_total - system_total

        with self._db.transaction():
            for row in preview["summaries"]:
                lock_id = self._period_locks.insert_lock(
                    {
                        "period_ym": payload.period_ym,
                        "fund_id": int(row["fund_id"]),
                        "opening_balance": int(row["opening_balance"]),
                        "total_in": int(row["total_in"]),
                        "total_out": int(row["total_out"]),
                        "closing_balance": int(row["closing_balance"]),
                        "physical_cash_counted": payload.physical_cash_counted,
                        "bank_statement_balance": payload.bank_statement_balance,
                        "discrepancy_idr": discrepancy,
                        "notes": payload.notes,
                        "locked_by": int(chairman["id"]),
                    }
                )
                self._audit.log(
                    int(chairman["id"]),
                    "period.lock",
                    "period_locks",
                    lock_id,
                    None,
                    {
                        "period_ym": payload.period_ym,
                        "fund_id": int(row["fund_id"]),
                        "closing_balance": int(row["closing_balance"]),
                        "discrepancy_idr": discrepancy,
                    },
                    ip_address,
                )

            if self._notifications is not None:
                self._notifications.notify_role(
                    "secretary",
                    "PERIOD_LOCKED",
                    f"Periode {payload.period_ym} Dikunci",
                    "Ketua Takmir telah mengunci buku besar periode ini.",
                    target_url=f"/calculations?period={payload.period_ym}",
                    severity="info",
                )
                if discrepancy != 0:
                    self._notifications.notify_role(
                        "chairman",
                        "PERIOD_DISCREPANCY",
                        f"Selisih Rekonsiliasi {payload.period_ym}",
                        f"Tercatat selisih rekonsiliasi sebesar Rp {discrepancy:,}.".replace(",", "."),
                        target_url=f"/calculations?period={payload.period_ym}",
                        severity="critical",
                    )

        return discrepancy

    @staticmethod
    def _period_bounds(period_ym: str) -> tuple[str, str]:
        year_str, month_str = period_ym.split("-")
        year, month = int(year_str), int(month_str)
        last_day = calendar.monthrange(year, month)[1]
        return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"
