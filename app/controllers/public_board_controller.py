"""Controller papan transparansi publik untuk jamaah masjid."""

from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.core.dependencies import AppContainer, build_view_context, get_container
from app.core.templates import templates

router = APIRouter()


@router.get("/transparansi", response_class=HTMLResponse)
def public_board(
    request: Request,
    container: AppContainer = Depends(get_container),
) -> HTMLResponse:
    today = date.today()
    week_start = (today - timedelta(days=today.weekday())).isoformat()
    week_end = (today + timedelta(days=6 - today.weekday())).isoformat()
    board = container.report_service.get_public_board(week_start, week_end)

    ctx = build_view_context(request, "Papan Transparansi Keuangan Masjid", auth_user=None)
    ctx["board"] = board
    return templates.TemplateResponse(request, "pages/public_board.html", ctx)
