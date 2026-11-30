-- 001_default_masjid.sql
-- Data awal kantong dana, akun kas, dan kategori standar masjid (idempoten via INSERT IGNORE)

INSERT IGNORE INTO funds (id, code, name, description, is_restricted, target_amount) VALUES
    (1, 'OPR', 'Dana Operasional', 'Kas rutin listrik, air, kebersihan, honor marbot, dan kegiatan ibadah.', 0, 0),
    (2, 'PEM', 'Dana Pembangunan', 'Dana terikat renovasi kubah, tempat wudhu, dan perluasan aula.', 1, 250000000),
    (3, 'SOS', 'Dana Sosial & Yatim', 'Dana terikat santunan anak yatim, dhuafa, dan tanggap bencana.', 1, 0),
    (4, 'ZIS', 'Dana Zakat & Infaq Terikat', 'Penyaluran zakat fitrah, zakat mal, dan fidyah sesuai asnaf.', 1, 0);

INSERT IGNORE INTO accounts (id, name, account_type, account_number, cached_balance) VALUES
    (1, 'Brankas Tunai Masjid', 'cash', NULL, 0),
    (2, 'Rekening Bank Syariah', 'bank', '7100-2200-88', 0),
    (3, 'Dompet QRIS Masjid', 'qris', 'QRIS-ALIKHLAS', 0);

INSERT IGNORE INTO categories (id, parent_id, default_fund_id, tx_type, name) VALUES
    (1, NULL, 1, 'income', 'Infaq Kotak Amal Jumat'),
    (2, NULL, 1, 'income', 'Infaq Kotak Amal Harian'),
    (3, NULL, 2, 'income', 'Donasi Pembangunan Masjid'),
    (4, NULL, 3, 'income', 'Donasi Yatim & Dhuafa'),
    (5, NULL, 4, 'income', 'Penerimaan Zakat & Fidyah'),
    (6, NULL, 1, 'income', 'Infaq Transfer & QRIS'),
    (7, NULL, 1, 'expense', 'Listrik, Air & Internet'),
    (8, NULL, 1, 'expense', 'Honor Imam, Khatib & Marbot'),
    (9, NULL, 1, 'expense', 'Kebersihan & Perlengkapan Ibadah'),
    (10, NULL, 1, 'expense', 'Konsumsi Kajian & Jumat Berkah'),
    (11, NULL, 2, 'expense', 'Material & Upah Pembangunan'),
    (12, NULL, 3, 'expense', 'Santunan Yatim & Dhuafa'),
    (13, NULL, 4, 'expense', 'Penyaluran Zakat ke Mustahik');
