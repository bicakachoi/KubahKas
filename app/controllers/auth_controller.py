"""Controller autentikasi pengguna Ketua Takmir dan Sekretaris."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.core.dependencies import (
    AppContainer,
    build_view_context,
    get_container,
    get_current_user,
    verify_csrf,
)
from app.core.flash import set_flash
from app.core.security import verify_password
from app.core.templates import templates

router = APIRouter()


@router.get("/login", response_class=HTMLResponse, response_model=None)
def show_login(
    request: Request,
    user: dict[str, Any] | None = Depends(get_current_user),
) -> HTMLResponse | RedirectResponse:
    if user is not None:
        return RedirectResponse("/", status_code=303)

    ctx = build_view_context(request, "Masuk ke KubahKas", auth_user=None)
    return templates.TemplateResponse(request, "pages/login.html", ctx)


@router.post("/login", dependencies=[Depends(verify_csrf)])
def login(
    request: Request,
    email: str = Form(""),
    password: str = Form(""),
    container: AppContainer = Depends(get_container),
) -> RedirectResponse:
    clean_email = email.strip().lower()[:150]
    if not clean_email or not password:
        set_flash(request.session, "error", "Email dan kata sandi wajib diisi.")
        return RedirectResponse("/login", status_code=303)

    user = container.users.find_by_email(clean_email)
    if (
        user is None
        or int(user.get("is_active") or 0) != 1
        or not verify_password(password, str(user.get("password_hash") or ""))
    ):
        set_flash(request.session, "error", "Email atau kata sandi tidak sesuai.")
        return RedirectResponse("/login", status_code=303)

    csrf_token = request.session.get("_csrf_token")
    request.session.clear()
    if csrf_token:
        request.session["_csrf_token"] = csrf_token
    request.session["auth_user"] = {
        "id": int(user["id"]),
        "full_name": str(user["full_name"]),
        "email": str(user["email"]),
        "role": str(user["role"]),
    }

    ip_addr = request.client.host if request.client else "127.0.0.1"
    container.audit_service.log(int(user["id"]), "auth.login", "users", int(user["id"]), ip_address=ip_addr)
    return RedirectResponse("/", status_code=303)


@router.post("/logout", dependencies=[Depends(verify_csrf)])
def logout(
    request: Request,
    user: dict[str, Any] | None = Depends(get_current_user),
    container: AppContainer = Depends(get_container),
) -> RedirectResponse:
    if user is not None:
        ip_addr = request.client.host if request.client else "127.0.0.1"
        container.audit_service.log(int(user["id"]), "auth.logout", "users", int(user["id"]), ip_address=ip_addr)
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
