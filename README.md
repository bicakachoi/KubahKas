# KubahKas

Sistem manajemen keuangan masjid berbasis Python 3.11+, FastAPI MVC, Jinja2, Pydantic v2, dan MySQL/MariaDB.

## Arsitektur Modular

Proyek memisahkan lapisan kode berdasarkan tanggung jawab:
- `app/config/`: Pengaturan aplikasi berbasis Pydantic Settings (`settings.py`).
- `app/core/`: Koneksi `PyMySQL` dan transaksi atomik (`database.py`), `SqlLoader` (`sql_loader.py`), hashing bcrypt dan CSRF (`security.py`), guard RBAC (`dependencies.py`), pesan flash (`flash.py`), serta engine template (`templates.py`).
- `app/schemas/`: Validasi input HTTP berbasis Pydantic v2 (`transaction.py`, `reconciliation.py`).
- `app/models/`: Kelas repository yang memuat kueri SQL terpisah via `SqlLoader`.
- `app/services/`: Logika bisnis (`LedgerService`, `FundCalculatorService`, `ReconciliationService`, `ReportExportService`, `AuditService`).
- `app/controllers/`: Router FastAPI MVC untuk autentikasi, dashboard, buku besar, kalkulasi tutup buku, laporan Jumat, dan papan transparansi.
- `app/views/`: Template HTML Jinja2 murni tanpa blok CSS atau JavaScript inline.
- `app/static/`: Stylesheet CSS minimalis (`css/`) dan modul ES6 JavaScript (`js/`).
- `database/`: Runner migrasi (`migrate.py`), skema DDL (`schema/`), data awal (`seeds/`), dan berkas kueri SQL murni (`queries/`).
- `tests/`: Pengujian unit logika keuangan menggunakan `pytest`.

## Pemangku Kepentingan (RBAC)

- **Ketua Takmir (`chairman`)**: Menyetujui atau menolak pengeluaran di atas Rp 2.000.000, mengunci periode tutup buku bulanan, dan meninjau log audit.
- **Sekretaris (`secretary`)**: Mencatat pemasukan, pengeluaran, transfer antar akun, melakukan rekonsiliasi fisik vs bank, serta menyusun keluaran laporan.
- **Jamaah (Publik Non-Login)**: Mengakses papan transparansi saldo kantong dana melalui rute `/transparansi`.

## Instalasi & Menjalankan Lokal

1. Pastikan Python 3.11+ dan MySQL/MariaDB tersedia.
2. Buat virtual environment lalu pasang dependensi:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

3. Salin `.env.example` menjadi `.env` dan sesuaikan kredensial basis data serta `SESSION_SECRET`.
4. Jalankan migrasi skema, seed, dan pembuatan akun awal:

```bash
python database/migrate.py
```

5. Jalankan aplikasi dan buka browser:

```bash
python main.py
```

Opsi tambahan saat pengembangan:

```bash
python main.py --reload --port 8080
```

6. Jika browser tidak terbuka, akses `http://127.0.0.1:8080/login` atau papan publik di `http://127.0.0.1:8080/transparansi`.

## Pengujian Unit

```bash
pytest
```

## Akun Awal Hasil Migrasi

- **Ketua Takmir**: `takmir@masjid.local` / `TakmirKubah2026!`
- **Sekretaris**: `sekretaris@masjid.local` / `SekretarisKubah2026!`

Ganti kata sandi akun awal sebelum sistem dipakai di lingkungan produksi.
