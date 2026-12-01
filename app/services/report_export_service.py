"""Layanan penyusunan Laporan Jumat, papan transparansi publik, dan ekspor CSV."""

from __future__ import annotations

import csv
import hashlib
import io
import json
from typing import Any

from app.repositories.report_model import ReportModel
from app.repositories.transaction_model import TransactionModel
from app.services.fund_calculator_service import FundCalculatorService


class ReportExportService:
    def __init__(
        self,
        reports: ReportModel,
        transactions: TransactionModel,
        calculator: FundCalculatorService,
    ) -> None:
        self._reports = reports
        self._transactions = transactions
        self._calculator = calculator

    def get_friday_bulletin(self, date_from: str, date_to: str) -> dict[str, Any]:
        rows = self._reports.friday_bulletin(date_from, date_to)
        incomes: list[dict[str, Any]] = []
        expenses: list[dict[str, Any]] = []
        total_income = 0
        total_expense = 0

        for row in rows:
            amount = int(row["amount_idr"])
            if row["tx_type"] == "income":
                incomes.append(row)
                total_income += amount
            else:
                expenses.append(row)
                total_expense += amount

        overview = self._calculator.get_fund_overview()
        seal_payload = {
            "date_from": date_from,
            "date_to": date_to,
            "total_income": total_income,
            "total_expense": total_expense,
            "total_balance": overview["total_balance"],
            "tx_numbers": [str(r.get("tx_number") or "") for r in rows],
        }
        integrity_hash = hashlib.sha256(
            json.dumps(seal_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()[:16].upper()

        return {
            "date_from": date_from,
            "date_to": date_to,
            "incomes": incomes,
            "expenses": expenses,
            "total_income": total_income,
            "total_expense": total_expense,
            "net_weekly": total_income - total_expense,
            "funds": overview["funds"],
            "total_balance": overview["total_balance"],
            "integrity_hash": integrity_hash,
        }

    def get_monthly_cashflow(self, date_from: str, date_to: str) -> list[dict[str, Any]]:
        return self._reports.monthly_cashflow(date_from, date_to)

    def get_financial_intelligence(self, total_balance: int, today_iso: str, start_90d_iso: str) -> dict[str, Any]:
        rows = self._reports.monthly_cashflow(start_90d_iso, today_iso)
        total_out = sum(int(r.get("total_expense") or 0) for r in rows)
        avg_monthly_burn = total_out / max(1, len(rows)) if rows else 0
        avg_weekly_burn = avg_monthly_burn / 4.33 if avg_monthly_burn > 0 else 0
        runway_weeks = round(total_balance / avg_weekly_burn, 1) if avg_weekly_burn > 0 else None
        trend = [
            {
                "ym": str(r.get("period_ym") or ""),
                "income": int(r.get("total_income") or 0),
                "expense": int(r.get("total_expense") or 0),
            }
            for r in rows
        ]
        return {
            "avg_weekly_burn": int(avg_weekly_burn),
            "runway_weeks": runway_weeks,
            "trend": trend,
        }

    def get_public_board(self, week_start: str, week_end: str) -> dict[str, Any]:
        overview = self._calculator.get_fund_overview()
        weekly = self._reports.public_summary(week_start, week_end)
        return {
            "week_start": week_start,
            "week_end": week_end,
            "weekly_income": int(weekly.get("weekly_income") or 0),
            "weekly_expense": int(weekly.get("weekly_expense") or 0),
            "funds": overview["funds"],
            "total_balance": overview["total_balance"],
        }

    def build_csv(self, date_from: str, date_to: str) -> bytes:
        rows = self._transactions.list_filtered(
            {"date_from": date_from, "date_to": date_to},
            limit=500,
        )
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow([
            "Nomor",
            "Tanggal",
            "Jenis",
            "Kantong Dana",
            "Akun Sumber",
            "Akun Tujuan",
            "Kategori",
            "Nominal (IDR)",
            "Status",
            "Keterangan",
            "Pencatat",
        ])

        for row in rows:
            writer.writerow([
                row["tx_number"],
                str(row["tx_date"]),
                row["tx_type"],
                row["fund_name"],
                row["account_name"],
                row.get("target_account_name") or "-",
                row.get("category_name") or "Transfer Internal",
                int(row["amount_idr"]),
                row["status"],
                row["description"],
                row["created_by_name"],
            ])

        return b"\xef\xbb\xbf" + buffer.getvalue().encode("utf-8")
