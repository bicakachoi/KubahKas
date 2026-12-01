"""Controller kalkulasi mutasi bulanan, rekonsiliasi fisik, dan tutup buku."""

from __future__ import annotations

import re
from datetime import date
from typing import Any
from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pydantic import ValidationError

from app.core.dependencies import (
    AppContainer,
    build_view_context,
    get_container,
    require_auth,
    require_chairman,
    verify_csrf,
)
from app.core.flash import set_flash
from app.core.templates import templates
from app.schemas.reconciliation import PeriodLockInput
from app.services.fund_calculator_service import DomainError

router = APIRouter(prefix="/calculations")

_PERIOD_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


@router.get("", response_class=HTMLResponse)
def calculations_page(
    request: Request,
    period: str = Query(""),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> HTMLResponse:
    period_ym = period.strip() if _PERIOD_RE.match(period.strip()) else date.today().strftime("%Y-%m")
    preview = container.reconciliation_service.preview_period(period_ym)
    audit_page = container.audit_service.paginate(page=1, per_page=15)

    ctx = build_view_context(request, "Kalkulasi & Tutup Buku", active_menu="calculations", auth_user=user)
    ctx.update(
        {
            "preview": preview,
            "audit_logs": audit_page["items"],
            "audit_meta": audit_page,
        }
    )
    return templates.TemplateResponse(request, "pages/reconciliation.html", ctx)


@router.get("/audit-logs", response_class=JSONResponse)
def audit_logs_api(
    q: str = Query(""),
    category: str = Query(""),
    page: int = Query(1, ge=1),
    per_page: int = Query(15, ge=5, le=50),
    _user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> JSONResponse:
    data = container.audit_service.paginate(q=q, category=category, page=page, per_page=per_page)
    for row in data["items"]:
        if row.get("created_at") is not None:
            row["created_at"] = str(row["created_at"])
    return JSONResponse(data)


@router.post("/lock", dependencies=[Depends(verify_csrf)])
def lock_period(
    request: Request,
    period_ym: str = Form(...),
    physical_cash_counted: str = Form(...),
    bank_statement_balance: str = Form(...),
    notes: str = Form(""),
    chairman: dict[str, Any] = Depends(require_chairman),
    container: AppContainer = Depends(get_container),
) -> RedirectResponse:
    try:
        payload = PeriodLockInput(
            period_ym=period_ym,
            physical_cash_counted=physical_cash_counted,
            bank_statement_balance=bank_statement_balance,
            notes=notes,
        )
        ip_addr = request.client.host if request.client else "127.0.0.1"
        discrepancy = container.reconciliation_service.lock_period(payload, chairman, ip_addr)
        if discrepancy == 0:
            diff_text = "Selisih Rp 0 (Cocok)."
        else:
            formatted = f"{discrepancy:,}".replace(",", ".")
            diff_text = f"Tercatat selisih sebesar Rp {formatted}."
        set_flash(request.session, "success", f"Periode {payload.period_ym} resmi dikunci. {diff_text}")
    except (ValidationError, DomainError, ValueError) as exc:
        detail = exc.errors()[0]["msg"] if isinstance(exc, ValidationError) else str(exc)
        set_flash(request.session, "error", detail)

    return RedirectResponse(f"/calculations?period={quote(period_ym)}", status_code=303)
