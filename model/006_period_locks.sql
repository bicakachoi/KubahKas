-- 006_period_locks.sql
-- Tabel penguncian periode tutup buku bulanan dan hasil rekonsiliasi

CREATE TABLE IF NOT EXISTS period_locks (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    period_ym CHAR(7) NOT NULL,
    fund_id BIGINT UNSIGNED NOT NULL,
    opening_balance BIGINT NOT NULL DEFAULT 0,
    total_in BIGINT NOT NULL DEFAULT 0,
    total_out BIGINT NOT NULL DEFAULT 0,
    closing_balance BIGINT NOT NULL DEFAULT 0,
    physical_cash_counted BIGINT NOT NULL DEFAULT 0,
    bank_statement_balance BIGINT NOT NULL DEFAULT 0,
    discrepancy_idr BIGINT NOT NULL DEFAULT 0,
    notes VARCHAR(255) NULL,
    locked_by BIGINT UNSIGNED NOT NULL,
    locked_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_period_fund (period_ym, fund_id),
    CONSTRAINT fk_lock_fund
        FOREIGN KEY (fund_id) REFERENCES funds (id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_lock_user
        FOREIGN KEY (locked_by) REFERENCES users (id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
