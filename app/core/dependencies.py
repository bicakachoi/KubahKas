"""Dependensi FastAPI untuk kontainer layanan, autentikasi, RBAC, dan CSRF."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from fastapi import Depends, HTTPException, Request

from app.config.settings import Settings, get_settings
from app.core.database import Database
from app.core.flash import consume_flashes
from app.core.security import get_csrf_token, verify_csrf_token
from app.core.sql_loader import SqlLoader
from app.repositories.account_model import AccountModel
from app.repositories.audit_model import AuditModel
from app.repositories.category_model import CategoryModel
from app.repositories.fund_model import FundModel
from app.repositories.notification_model import NotificationModel
from app.repositories.period_lock_model import PeriodLockModel
from app.repositories.report_model import ReportModel
from app.repositories.transaction_model import TransactionModel
from app.repositories.user_model import UserModel
from app.services.audit_service import AuditService
from app.services.fund_calculator_service import FundCalculatorService
from app.services.ledger_service import LedgerService
from app.services.notification_service import NotificationService
from app.services.reconciliation_service import ReconciliationService
from app.services.report_export_service import ReportExportService


class AuthRedirectException(Exception):
    """Mengarahkan pengguna tak terautentikasi menuju halaman login."""

    def __init__(self, target: str = "/login") -> None:
        self.target = target


class AppContainer:
    """Merangkai seluruh Model dan Service aplikasi."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.db = Database(settings)
        self.sql = SqlLoader(settings.queries_dir)

        self.users = UserModel(self.db, self.sql)
        self.funds = FundModel(self.db, self.sql)
        self.accounts = AccountModel(self.db, self.sql)
        self.categories = CategoryModel(self.db, self.sql)
        self.period_locks = PeriodLockModel(self.db, self.sql)
        self.transactions = TransactionModel(self.db, self.sql)
        self.reports = ReportModel(self.db, self.sql)
        self.audits = AuditModel(self.db, self.sql)
        self.notifications = NotificationModel(self.db, self.sql)

        self.audit_service = AuditService(self.audits)
        self.notification_service = NotificationService(self.notifications)
        self.calculator_service = FundCalculatorService(self.funds, self.accounts)
        self.ledger_service = LedgerService(
            self.db,
            self.transactions,
            self.accounts,
            self.period_locks,
            self.calculator_service,
            self.audit_service,
            settings,
            self.notification_service,
        )
        self.reconciliation_service = ReconciliationService(
            self.db,
            self.period_locks,
            self.accounts,
            self.audit_service,
            self.notification_service,
        )
        self.report_service = ReportExportService(
            self.reports,
            self.transactions,
            self.calculator_service,
        )


@lru_cache(maxsize=1)
def get_container() -> AppContainer:
    return AppContainer(get_settings())


def get_current_user(request: Request) -> dict[str, Any] | None:
    user = request.session.get("auth_user")
    return dict(user) if isinstance(user, dict) else None


def require_auth(user: dict[str, Any] | None = Depends(get_current_user)) -> dict[str, Any]:
    if user is None:
        raise AuthRedirectException("/login")
    return user


def require_chairman(user: dict[str, Any] = Depends(require_auth)) -> dict[str, Any]:
    if user.get("role") != "chairman":
        raise HTTPException(status_code=403, detail="Akses khusus Ketua Takmir.")
    return user


async def verify_csrf(request: Request) -> None:
    if request.method.upper() != "POST":
        return
    form = await request.form()
    submitted = form.get("_csrf") or request.headers.get("X-CSRF-Token")
    if not verify_csrf_token(request.session, submitted if isinstance(submitted, str) else None):
        raise HTTPException(status_code=403, detail="Token CSRF tidak valid atau kedaluwarsa.")


def build_view_context(
    request: Request,
    page_title: str,
    active_menu: str = "",
    auth_user: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Menyusun variabel konteks standar untuk seluruh template Jinja2."""
    settings = get_settings()
    return {
        "request": request,
        "page_title": page_title,
        "active_menu": active_menu,
        "auth_user": auth_user,
        "app_config": settings,
        "csrf_token": get_csrf_token(request.session),
        "flashes": consume_flashes(request.session),
    }
