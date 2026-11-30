"""Launcher utama KubahKas untuk menjalankan server web dan membuka browser."""

from __future__ import annotations

import argparse
import os
import threading
import webbrowser

import uvicorn

from app.main import app


def parse_args() -> argparse.Namespace:
    """Membaca opsi host, port, reload, dan browser dari argumen CLI."""
    parser = argparse.ArgumentParser(description="Menjalankan aplikasi web KubahKas.")
    parser.add_argument("--host", default=os.getenv("APP_HOST", "127.0.0.1"), help="Alamat bind server")
    parser.add_argument("--port", type=int, default=int(os.getenv("APP_PORT", "8080")), help="Port HTTP server")
    parser.add_argument("--reload", action="store_true", help="Aktifkan auto-reload saat pengembangan")
    parser.add_argument("--no-browser", action="store_true", help="Jangan buka browser otomatis")
    return parser.parse_args()


def _schedule_browser(url: str) -> None:
    timer = threading.Timer(1.2, webbrowser.open, args=(url,))
    timer.daemon = True
    timer.start()


def main() -> None:
    """Memulai server Uvicorn dan membuka antarmuka login KubahKas di browser."""
    args = parse_args()
    browser_host = "127.0.0.1" if args.host in ("0.0.0.0", "::") else args.host
    login_url = f"http://{browser_host}:{args.port}/login"
    board_url = f"http://{browser_host}:{args.port}/transparansi"

    print(f"KubahKas berjalan di {login_url}")
    print(f"Papan Transparansi Jamaah: {board_url}")

    if not args.no_browser:
        _schedule_browser(login_url)

    if args.reload:
        uvicorn.run("main:app", host=args.host, port=args.port, reload=True)
        return

    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
