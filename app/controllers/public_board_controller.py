"""Controller papan transparansi publik untuk jamaah masjid."""

from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse

from app.core.dependencies import AppContainer, build_view_context, get_container
from app.core.templates import templates

router = APIRouter()


@router.get("/transparansi", response_class=HTMLResponse)
def public_board(
    request: Request,
    date_from: str = Query(""),
    date_to: str = Query(""),
    preset: str = Query(""),
    container: AppContainer = Depends(get_container),
) -> HTMLResponse:
    today = date.today()
    this_week_start = today - timedelta(days=today.weekday())
    this_week_end = this_week_start + timedelta(days=6)

    clean_preset = preset.strip()
    if clean_preset == "last_week":
        start_dt = this_week_start - timedelta(days=7)
        end_dt = this_week_start - timedelta(days=1)
        active_preset = "last_week"
    elif clean_preset == "this_month":
        start_dt = today.replace(day=1)
        end_dt = today
        active_preset = "this_month"
    elif date_from.strip() and date_to.strip():
        start_dt = None
        end_dt = None
        active_preset = "custom"
    else:
        start_dt = this_week_start
        end_dt = this_week_end
        active_preset = "this_week"

    week_start = date_from.strip() if start_dt is None else start_dt.isoformat()
    week_end = date_to.strip() if end_dt is None else end_dt.isoformat()

    board = container.report_service.get_public_board(week_start, week_end)
    bulletin = container.report_service.get_friday_bulletin(week_start, week_end)

    ctx = build_view_context(request, "Papan Transparansi Keuangan Masjid", auth_user=None)
    ctx["board"] = board
    ctx["bulletin"] = bulletin
    ctx["active_preset"] = active_preset
    return templates.TemplateResponse(request, "pages/public_board.html", ctx)
