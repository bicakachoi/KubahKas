"""Layanan pencatatan kas, gerbang persetujuan Ketua Takmir, dan pembalikan entri."""

from __future__ import annotations

import secrets
from datetime import date, datetime
from pathlib import Path
from typing import Any

from app.config.settings import Settings
from app.core.database import Database
from app.repositories.account_model import AccountModel
from app.repositories.period_lock_model import PeriodLockModel
from app.repositories.transaction_model import TransactionModel
from app.schemas.transaction import TransactionInput
from app.services.audit_service import AuditService
from app.services.fund_calculator_service import DomainError, FundCalculatorService
from app.services.notification_service import NotificationService


def detect_receipt_extension(raw_bytes: bytes) -> str | None:
    """Memvalidasi tanda tangan byte awal file bukti (JPG, PNG, PDF)."""
    if raw_bytes.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if raw_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if raw_bytes.startswith(b"%PDF-"):
        return "pdf"
    return None


class LedgerService:
    def __init__(
        self,
        db: Database,
        transactions: TransactionModel,
        accounts: AccountModel,
        period_locks: PeriodLockModel,
        calculator: FundCalculatorService,
        audit: AuditService,
        settings: Settings,
        notifications: NotificationService | None = None,
    ) -> None:
        self._db = db
        self._transactions = transactions
        self._accounts = accounts
        self._period_locks = period_locks
        self._calculator = calculator
        self._audit = audit
        self._settings = settings
        self._notifications = notifications

    def check_anomaly(
        self,
        tx_type: str,
        fund_id: int,
        tx_date: str,
        amount_idr: int,
    ) -> dict[str, Any]:
        rows = self._transactions.list_filtered(
            {
                "tx_type": tx_type,
                "fund_id": fund_id,
                "date_from": tx_date,
                "date_to": tx_date,
            },
            limit=50,
        )
        active = [r for r in rows if r.get("status") not in ("rejected", "reversed")]
        duplicates = [r for r in active if int(r.get("amount_idr") or 0) == int(amount_idr)]
        daily_sum = sum(int(r.get("amount_idr") or 0) for r in active) + int(amount_idr)
        threshold = int(self._settings.approval_threshold_idr)
        split_warning = (
            tx_type == "expense"
            and 0 < int(amount_idr) <= threshold
            and len(active) > 0
            and daily_sum > threshold
        )
        return {
            "duplicate_warning": len(duplicates) > 0,
            "duplicate_ref": str(duplicates[0].get("tx_number") or "") if duplicates else "",
            "split_warning": split_warning,
            "daily_total": daily_sum,
            "threshold": threshold,
        }

    def record(
        self,
        payload: TransactionInput,
        actor: dict[str, Any],
        receipt_bytes: bytes | None = None,
        ip_address: str = "127.0.0.1",
    ) -> dict[str, Any]:
        tx_date_str = payload.tx_date.isoformat()
        period_ym = tx_date_str[:7]

        if self._period_locks.is_period_locked(period_ym, payload.fund_id):
            raise DomainError(f"Periode {period_ym} sudah dikunci oleh Ketua Takmir.")

        target_account_id = payload.target_account_id
        category_id = payload.category_id

        if payload.tx_type == "transfer":
            if target_account_id is None or target_account_id == payload.account_id:
                raise DomainError("Transfer antar akun memerlukan akun tujuan yang berbeda.")
            category_id = None
        else:
            target_account_id = None
            if category_id is None or category_id <= 0:
                raise DomainError("Kategori wajib dipilih untuk kas masuk atau keluar.")

        if payload.tx_type == "expense":
            self._calculator.assert_sufficient_fund_balance(payload.fund_id, payload.amount_idr)

        receipt_filename = self._store_receipt(receipt_bytes)

        needs_approval = (
            payload.tx_type == "expense"
            and payload.amount_idr > self._settings.approval_threshold_idr
            and actor["role"] != "chairman"
        )

        status = "pending_approval" if needs_approval else "posted"
        approved_by = int(actor["id"]) if (status == "posted" and actor["role"] == "chairman") else None
        approved_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if approved_by is not None else None

        with self._db.transaction():
            tx_number = self._generate_tx_number(payload.tx_type, tx_date_str)
            tx_id = self._transactions.insert(
                {
                    "tx_number": tx_number,
                    "tx_date": tx_date_str,
                    "tx_type": payload.tx_type,
                    "fund_id": payload.fund_id,
                    "account_id": payload.account_id,
                    "target_account_id": target_account_id,
                    "category_id": category_id,
                    "amount_idr": payload.amount_idr,
                    "description": payload.description,
                    "receipt_path": receipt_filename,
                    "status": status,
                    "reversal_of_id": None,
                    "created_by": int(actor["id"]),
                    "approved_by": approved_by,
                    "approved_at": approved_at,
                }
            )

            if status == "posted":
                self._apply_account_balance(
                    payload.tx_type,
                    payload.account_id,
                    target_account_id,
                    payload.amount_idr,
                )

            created = self._transactions.find_by_id(tx_id)
            self._audit.log(int(actor["id"]), "transaction.create", "transactions", tx_id, None, created, ip_address)
            if status == "pending_approval" and self._notifications is not None:
                self._notifications.notify_role(
                    "chairman",
                    "TX_PENDING_APPROVAL",
                    f"Pengajuan Pengeluaran {tx_number}",
                    f"{actor['full_name']} mengajukan pengeluaran Rp {payload.amount_idr:,} ({payload.description}).".replace(",", "."),
                    target_url="/transactions",
                    severity="warning",
                )
            elif payload.tx_type == "expense" and actor.get("role") == "secretary" and self._notifications is not None:
                anomaly = self.check_anomaly(payload.tx_type, payload.fund_id, payload.tx_date.isoformat(), 0)
                if int(anomaly["daily_total"]) > int(anomaly["threshold"]):
                    self._notifications.notify_role(
                        "chairman",
                        "TX_SPLIT_ALERT",
                        f"Deteksi Akumulasi Pengeluaran ({tx_number})",
                        f"Total pengeluaran harian pada dana ini mencapai Rp {int(anomaly['daily_total']):,}.".replace(",", "."),
                        target_url="/transactions",
                        severity="warning",
                    )
            return created or {"id": tx_id, "status": status, "tx_number": tx_number}

    def approve(self, tx_id: int, chairman: dict[str, Any], ip_address: str = "127.0.0.1") -> None:
        if chairman["role"] != "chairman":
            raise DomainError("Hanya Ketua Takmir yang berwenang menyetujui transaksi.")

        tx = self._transactions.find_by_id(tx_id)
        if tx is None or tx["status"] != "pending_approval":
            raise DomainError("Transaksi tidak ditemukan atau tidak menunggu persetujuan.")

        period_ym = str(tx["tx_date"])[:7]
        if self._period_locks.is_period_locked(period_ym, int(tx["fund_id"])):
            raise DomainError("Periode transaksi sudah dikunci.")

        if tx["tx_type"] == "expense":
            self._calculator.assert_sufficient_fund_balance(int(tx["fund_id"]), int(tx["amount_idr"]))

        with self._db.transaction():
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._transactions.update_status(tx_id, "posted", int(chairman["id"]), now, None)
            self._apply_account_balance(
                str(tx["tx_type"]),
                int(tx["account_id"]),
                int(tx["target_account_id"]) if tx["target_account_id"] is not None else None,
                int(tx["amount_idr"]),
            )
            after = self._transactions.find_by_id(tx_id)
            self._audit.log(int(chairman["id"]), "transaction.approve", "transactions", tx_id, tx, after, ip_address)
            if self._notifications is not None and tx.get("created_by") is not None:
                self._notifications.notify_user(
                    int(tx["created_by"]),
                    "TX_APPROVED",
                    f"Pengajuan {tx['tx_number']} Disetujui",
                    f"Ketua Takmir menyetujui pengeluaran sebesar Rp {int(tx['amount_idr']):,}.".replace(",", "."),
                    target_url="/transactions",
                    severity="info",
                )

    def reject(self, tx_id: int, chairman: dict[str, Any], reason: str, ip_address: str = "127.0.0.1") -> None:
        if chairman["role"] != "chairman":
            raise DomainError("Hanya Ketua Takmir yang berwenang menolak transaksi.")

        tx = self._transactions.find_by_id(tx_id)
        if tx is None or tx["status"] != "pending_approval":
            raise DomainError("Transaksi tidak ditemukan atau tidak menunggu persetujuan.")

        clean_reason = reason.strip() or "Ditolak oleh Ketua Takmir"

        with self._db.transaction():
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._transactions.update_status(tx_id, "rejected", int(chairman["id"]), now, clean_reason[:255])
            after = self._transactions.find_by_id(tx_id)
            self._audit.log(int(chairman["id"]), "transaction.reject", "transactions", tx_id, tx, after, ip_address)
            if self._notifications is not None and tx.get("created_by") is not None:
                self._notifications.notify_user(
                    int(tx["created_by"]),
                    "TX_REJECTED",
                    f"Pengajuan {tx['tx_number']} Ditolak",
                    f"Alasan: {clean_reason[:180]}",
                    target_url="/transactions",
                    severity="critical",
                )

    def reverse(
        self,
        tx_id: int,
        actor: dict[str, Any],
        reason: str,
        ip_address: str = "127.0.0.1",
    ) -> dict[str, Any]:
        tx = self._transactions.find_by_id(tx_id)
        if tx is None or tx["status"] != "posted":
            raise DomainError("Transaksi harus berstatus posted untuk dibuat entri pembalik.")
        if tx.get("reversal_of_id") is not None:
            raise DomainError("Entri pembalik tidak dapat dibalik ulang.")

        today_str = date.today().isoformat()
        today_period = today_str[:7]
        fund_id = int(tx["fund_id"])

        if self._period_locks.is_period_locked(today_period, fund_id):
            raise DomainError("Periode berjalan sudah dikunci.")

        negated_amount = -int(tx["amount_idr"])
        note = f"[PEMBALIKAN {tx['tx_number']}] {reason.strip() or 'Koreksi pencatatan'}"

        with self._db.transaction():
            rev_number = self._generate_tx_number(str(tx["tx_type"]), today_str)
            rev_id = self._transactions.insert(
                {
                    "tx_number": rev_number,
                    "tx_date": today_str,
                    "tx_type": tx["tx_type"],
                    "fund_id": fund_id,
                    "account_id": int(tx["account_id"]),
                    "target_account_id": int(tx["target_account_id"]) if tx["target_account_id"] is not None else None,
                    "category_id": int(tx["category_id"]) if tx["category_id"] is not None else None,
                    "amount_idr": negated_amount,
                    "description": note[:255],
                    "receipt_path": None,
                    "status": "posted",
                    "reversal_of_id": tx_id,
                    "created_by": int(actor["id"]),
                    "approved_by": int(actor["id"]),
                    "approved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
            )

            orig_period = str(tx["tx_date"])[:7]
            if not self._period_locks.is_period_locked(orig_period, fund_id):
                orig_approved_at = (
                    tx["approved_at"].strftime("%Y-%m-%d %H:%M:%S")
                    if hasattr(tx.get("approved_at"), "strftime")
                    else tx.get("approved_at")
                )
                self._transactions.update_status(
                    tx_id,
                    "reversed",
                    int(tx["approved_by"]) if tx.get("approved_by") is not None else None,
                    orig_approved_at,
                    None,
                )

            self._apply_account_balance(
                str(tx["tx_type"]),
                int(tx["account_id"]),
                int(tx["target_account_id"]) if tx["target_account_id"] is not None else None,
                negated_amount,
            )

            rev_row = self._transactions.find_by_id(rev_id)
            self._audit.log(int(actor["id"]), "transaction.reverse", "transactions", tx_id, tx, rev_row, ip_address)
            if self._notifications is not None:
                self._notifications.notify_role(
                    "chairman",
                    "TX_REVERSED",
                    f"Koreksi / Reversal {tx['tx_number']}",
                    f"{actor['full_name']} membuat entri pembalik ({rev_number}).",
                    target_url="/transactions",
                    severity="warning",
                )
            return rev_row or {"id": rev_id, "tx_number": rev_number}

    def _apply_account_balance(
        self,
        tx_type: str,
        account_id: int,
        target_account_id: int | None,
        amount_idr: int,
    ) -> None:
        if tx_type == "income":
            self._accounts.adjust_cached_balance(account_id, amount_idr)
        elif tx_type == "expense":
            self._accounts.adjust_cached_balance(account_id, -amount_idr)
        elif tx_type == "transfer" and target_account_id is not None:
            self._accounts.adjust_cached_balance(account_id, -amount_idr)
            self._accounts.adjust_cached_balance(target_account_id, amount_idr)

    def _generate_tx_number(self, tx_type: str, tx_date: str) -> str:
        code = {"income": "KM", "expense": "KK", "transfer": "TF"}.get(tx_type, "TX")
        ym = tx_date[:7].replace("-", "")
        prefix = f"{code}-{ym}-"
        seq = self._transactions.count_by_number_prefix(prefix) + 1
        return f"{prefix}{seq:04d}"

    def _store_receipt(self, receipt_bytes: bytes | None) -> str | None:
        if not receipt_bytes:
            return None
        if len(receipt_bytes) > self._settings.upload_max_bytes:
            raise DomainError("Ukuran bukti transaksi melebihi batas 2 MB.")

        ext = detect_receipt_extension(receipt_bytes)
        if ext is None:
            raise DomainError("Format bukti harus JPG, PNG, atau PDF.")

        storage_dir: Path = self._settings.receipt_storage_path
        storage_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{secrets.token_hex(8)}.{ext}"
        (storage_dir / filename).write_bytes(receipt_bytes)
        return filename
