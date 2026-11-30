"""Layanan penyusunan Laporan Jumat, papan transparansi publik, dan ekspor CSV."""

from __future__ import annotations

import csv
import io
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
        }

    def get_monthly_cashflow(self, date_from: str, date_to: str) -> list[dict[str, Any]]:
        return self._reports.monthly_cashflow(date_from, date_to)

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
