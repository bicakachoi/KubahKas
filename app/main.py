"""Titik masuk utama aplikasi FastAPI KubahKas."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config.settings import get_settings
from app.controllers import (
    auth_controller,
    calculation_controller,
    dashboard_controller,
    notification_controller,
    public_board_controller,
    report_controller,
    transaction_controller,
)
from app.core.dependencies import AuthRedirectException


def create_app() -> FastAPI:
    """Membangun dan mengonfigurasi instance FastAPI MVC."""
    settings = get_settings()
    app = FastAPI(title=settings.app_name, docs_url=None, redoc_url=None)

    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.session_secret,
        session_cookie="kubahkas_sid",
        same_site="lax",
        https_only=settings.app_env == "production",
    )

    app.mount("/public", StaticFiles(directory=str(settings.static_dir)), name="public")

    @app.exception_handler(AuthRedirectException)
    async def handle_auth_redirect(_request: Request, exc: AuthRedirectException) -> RedirectResponse:
        return RedirectResponse(exc.target, status_code=303)

    @app.get("/sw.js", include_in_schema=False)
    async def service_worker() -> FileResponse:
        return FileResponse(
            settings.static_dir / "sw.js",
            media_type="application/javascript",
            headers={"Service-Worker-Allowed": "/"},
        )

    app.include_router(auth_controller.router)
    app.include_router(dashboard_controller.router)
    app.include_router(transaction_controller.router)
    app.include_router(calculation_controller.router)
    app.include_router(report_controller.router)
    app.include_router(public_board_controller.router)
    app.include_router(notification_controller.router)

    return app


app = create_app()
