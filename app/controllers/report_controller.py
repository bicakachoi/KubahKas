"""Controller keluaran keuangan: Laporan Jumat siap cetak dan ekspor CSV."""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, Response

from app.core.dependencies import (
    AppContainer,
    build_view_context,
    get_container,
    require_auth,
)
from app.core.templates import templates

router = APIRouter(prefix="/reports")


@router.get("", response_class=HTMLResponse)
def friday_report(
    request: Request,
    date_from: str = Query(""),
    date_to: str = Query(""),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> HTMLResponse:
    today = date.today()
    default_from = (today - timedelta(days=7)).isoformat()
    default_to = today.isoformat()

    d_from = _safe_date(date_from, default_from)
    d_to = _safe_date(date_to, default_to)

    bulletin = container.report_service.get_friday_bulletin(d_from, d_to)

    end_dt = date.fromisoformat(d_to)
    last_day = calendar.monthrange(end_dt.year, end_dt.month)[1]
    month_start = f"{end_dt.year:04d}-{end_dt.month:02d}-01"
    month_end = f"{end_dt.year:04d}-{end_dt.month:02d}-{last_day:02d}"
    monthly = container.report_service.get_monthly_cashflow(month_start, month_end)

    ctx = build_view_context(request, "Keluaran Keuangan & Laporan Jumat", active_menu="reports", auth_user=user)
    ctx.update({"bulletin": bulletin, "monthly_cashflow": monthly})
    return templates.TemplateResponse(request, "pages/report_friday.html", ctx)


@router.get("/csv")
def export_csv(
    date_from: str = Query(""),
    date_to: str = Query(""),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> Response:
    today = date.today()
    d_from = _safe_date(date_from, f"{today.year:04d}-{today.month:02d}-01")
    d_to = _safe_date(date_to, today.isoformat())

    csv_bytes = container.report_service.build_csv(d_from, d_to)
    filename = f"kubahkas-laporan-{d_from}-sd-{d_to}.csv"
    return Response(
        content=csv_bytes,
        media_type="text/csv; charset=UTF-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _safe_date(raw: str, fallback: str) -> str:
    try:
        return date.fromisoformat(raw.strip()).isoformat()
    except ValueError:
        return fallback
