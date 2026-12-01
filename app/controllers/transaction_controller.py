"""Controller buku besar transaksi, unggah nota, persetujuan, dan pembalikan entri."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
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
from app.schemas.transaction import TransactionInput
from app.services.fund_calculator_service import DomainError

router = APIRouter(prefix="/transactions")


@router.get("", response_class=HTMLResponse)
def list_transactions(
    request: Request,
    tx_type: str = Query(""),
    fund_id: int = Query(0),
    status: str = Query(""),
    date_from: str = Query(""),
    date_to: str = Query(""),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> HTMLResponse:
    clean_type = tx_type if tx_type in ("", "income", "expense", "transfer") else ""
    clean_status = status if status in ("", "pending_approval", "posted", "reversed", "rejected") else ""

    filters = {
        "tx_type": clean_type,
        "fund_id": fund_id if fund_id > 0 else 0,
        "status": clean_status,
        "date_from": _safe_iso_date(date_from),
        "date_to": _safe_iso_date(date_to),
    }

    ctx = build_view_context(request, "Buku Besar Transaksi", active_menu="ledger", auth_user=user)
    ctx.update(
        {
            "filters": filters,
            "funds": container.funds.all_with_balances(),
            "transactions": container.transactions.list_filtered(filters, limit=150),
            "pending_transactions": container.transactions.list_pending(),
        }
    )
    return templates.TemplateResponse(request, "pages/ledger_list.html", ctx)


@router.get("/new", response_class=HTMLResponse)
def create_transaction_form(
    request: Request,
    type: str = Query("income"),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> HTMLResponse:
    preset_type = type if type in ("income", "expense", "transfer") else "income"
    ctx = build_view_context(request, "Catat Transaksi Keuangan", active_menu="ledger_new", auth_user=user)
    ctx.update(
        {
            "preset_type": preset_type,
            "today_iso": date.today().isoformat(),
            "funds": container.funds.all_with_balances(),
            "accounts": container.accounts.all_with_balances(),
            "categories": container.categories.all_active(),
        }
    )
    return templates.TemplateResponse(request, "pages/ledger_form.html", ctx)


@router.get("/check-anomaly", response_class=JSONResponse)
def check_anomaly_endpoint(
    tx_type: str = Query("expense"),
    fund_id: int = Query(1, ge=1),
    tx_date: str = Query(""),
    amount_idr: int = Query(0, ge=0),
    _user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> JSONResponse:
    safe_date = tx_date.strip() or date.today().isoformat()
    result = container.ledger_service.check_anomaly(tx_type, fund_id, safe_date, amount_idr)
    return JSONResponse(result)


@router.post("/store", dependencies=[Depends(verify_csrf)])
async def store_transaction(
    request: Request,
    tx_date: str = Form(...),
    tx_type: str = Form(...),
    fund_id: int = Form(...),
    account_id: int = Form(...),
    target_account_id: str = Form(""),
    category_id: str = Form(""),
    amount_idr: str = Form(...),
    description: str = Form(...),
    receipt: UploadFile | None = File(default=None),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> RedirectResponse:
    try:
        payload = TransactionInput(
            tx_date=tx_date,
            tx_type=tx_type,
            fund_id=fund_id,
            account_id=account_id,
            target_account_id=target_account_id,
            category_id=category_id,
            amount_idr=amount_idr,
            description=description,
        )
        receipt_bytes = await receipt.read() if receipt and receipt.filename else None
        ip_addr = request.client.host if request.client else "127.0.0.1"
        created = container.ledger_service.record(payload, user, receipt_bytes, ip_addr)

        if created["status"] == "pending_approval":
            msg = f"Transaksi {created['tx_number']} disimpan dan menunggu persetujuan Ketua Takmir."
        else:
            msg = f"Transaksi {created['tx_number']} berhasil diposting ke buku besar."
        set_flash(request.session, "success", msg)
        return RedirectResponse("/transactions", status_code=303)
    except (ValidationError, DomainError, ValueError) as exc:
        detail = exc.errors()[0]["msg"] if isinstance(exc, ValidationError) else str(exc)
        set_flash(request.session, "error", detail)
        return RedirectResponse(f"/transactions/new?type={quote(tx_type)}", status_code=303)


@router.post("/approve", dependencies=[Depends(verify_csrf)])
def approve_transaction(
    request: Request,
    tx_id: int = Form(...),
    chairman: dict[str, Any] = Depends(require_chairman),
    container: AppContainer = Depends(get_container),
) -> RedirectResponse:
    try:
        ip_addr = request.client.host if request.client else "127.0.0.1"
        container.ledger_service.approve(tx_id, chairman, ip_addr)
        set_flash(request.session, "success", "Pengeluaran disetujui dan saldo buku besar diperbarui.")
    except DomainError as exc:
        set_flash(request.session, "error", str(exc))
    return RedirectResponse("/transactions", status_code=303)


@router.post("/reject", dependencies=[Depends(verify_csrf)])
def reject_transaction(
    request: Request,
    tx_id: int = Form(...),
    reason: str = Form("Tidak disetujui Ketua Takmir"),
    chairman: dict[str, Any] = Depends(require_chairman),
    container: AppContainer = Depends(get_container),
) -> RedirectResponse:
    try:
        ip_addr = request.client.host if request.client else "127.0.0.1"
        container.ledger_service.reject(tx_id, chairman, reason, ip_addr)
        set_flash(request.session, "success", "Pengajuan pengeluaran ditolak.")
    except DomainError as exc:
        set_flash(request.session, "error", str(exc))
    return RedirectResponse("/transactions", status_code=303)


@router.post("/reverse", dependencies=[Depends(verify_csrf)])
def reverse_transaction(
    request: Request,
    tx_id: int = Form(...),
    reason: str = Form("Koreksi pencatatan buku besar"),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> RedirectResponse:
    try:
        ip_addr = request.client.host if request.client else "127.0.0.1"
        rev = container.ledger_service.reverse(tx_id, user, reason, ip_addr)
        set_flash(request.session, "success", f"Entri pembalik {rev['tx_number']} dicatat ke buku besar.")
    except DomainError as exc:
        set_flash(request.session, "error", str(exc))
    return RedirectResponse("/transactions", status_code=303)


@router.get("/receipt")
def view_receipt(
    id: int = Query(0),
    user: dict[str, Any] = Depends(require_auth),
    container: AppContainer = Depends(get_container),
) -> FileResponse:
    tx = container.transactions.find_by_id(id) if id > 0 else None
    if tx is None or not tx.get("receipt_path"):
        raise HTTPException(status_code=404, detail="Bukti transaksi tidak tersedia.")

    base_dir = container.settings.receipt_storage_path.resolve()
    filename = Path(str(tx["receipt_path"])).name
    target = (base_dir / filename).resolve()

    if not target.is_relative_to(base_dir) or not target.is_file():
        raise HTTPException(status_code=404, detail="Berkas bukti tidak ditemukan.")

    mime_map = {".jpg": "image/jpeg", ".png": "image/png", ".pdf": "application/pdf"}
    media_type = mime_map.get(target.suffix.lower(), "application/octet-stream")
    return FileResponse(target, media_type=media_type, filename=filename)


def _safe_iso_date(raw: str) -> str:
    try:
        return date.fromisoformat(raw.strip()).isoformat()
    except ValueError:
        return ""
