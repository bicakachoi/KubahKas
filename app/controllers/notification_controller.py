"""Controller API notifikasi perangkat & pusat pemberitahuan stakeholder."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Form, Query
from fastapi.responses import JSONResponse

from app.core.dependencies import AppContainer, get_container, require_auth, verify_csrf

router = APIRouter(prefix="/notifications")


@router.get("", response_class=JSONResponse)
def list_notifications(
    limit: int = Query(30, ge=5, le=100),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> JSONResponse:
    feed = container.notification_service.feed_for_user(user, limit=limit)
    return JSONResponse(feed)


@router.post("/read", response_class=JSONResponse, dependencies=[Depends(verify_csrf)])
def mark_notifications_read(
    notif_id: int = Form(0),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> JSONResponse:
    if notif_id > 0:
        container.notification_service.mark_read(notif_id, user)
    else:
        container.notification_service.mark_all_read(user)
    return JSONResponse(container.notification_service.feed_for_user(user))


@router.post("/test", response_class=JSONResponse, dependencies=[Depends(verify_csrf)])
def send_test_notification(
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> JSONResponse:
    container.notification_service.notify_user(
        int(user["id"]),
        "SYSTEM_TEST_ALERT",
        "Uji Notifikasi Perangkat KubahKas",
        f"Notifikasi aktif untuk {user['full_name']} ({user['role']}).",
        target_url="/",
        severity="info",
    )
    return JSONResponse(container.notification_service.feed_for_user(user))
