"""Controller halaman ringkasan utama (Dashboard)."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.core.dependencies import (
    AppContainer,
    build_view_context,
    get_container,
    require_auth,
)
from app.core.templates import templates

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def dashboard(
    request: Request,
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> HTMLResponse:
    today = date.today()
    week_start = (today - timedelta(days=today.weekday())).isoformat()
    week_end = (today + timedelta(days=6 - today.weekday())).isoformat()

    fund_overview = container.calculator_service.get_fund_overview()
    accounts = container.calculator_service.get_account_overview()
    recent_tx = container.transactions.list_filtered({}, limit=10)
    pending_tx = container.transactions.list_pending()
    weekly_summary = container.report_service.get_public_board(week_start, week_end)
    start_90d = (today - timedelta(days=90)).isoformat()
    intel = container.report_service.get_financial_intelligence(
        fund_overview["total_balance"], today.isoformat(), start_90d
    )

    locks = container.period_locks.all_locks()
    container.notification_service.check_smart_reminders(user, fund_overview["funds"], locks, today)

    ctx = build_view_context(request, "Ringkasan Keuangan", active_menu="dashboard", auth_user=user)
    ctx.update(
        {
            "funds": fund_overview["funds"],
            "total_balance": fund_overview["total_balance"],
            "accounts": accounts,
            "recent_transactions": recent_tx,
            "pending_transactions": pending_tx,
            "weekly_income": weekly_summary["weekly_income"],
            "weekly_expense": weekly_summary["weekly_expense"],
            "intel": intel,
        }
    )
    return templates.TemplateResponse(request, "pages/dashboard.html", ctx)
