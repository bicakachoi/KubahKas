-- 005_transactions.sql
-- Tabel buku besar transaksi kas masuk, kas keluar, dan pemindahan antar akun

CREATE TABLE IF NOT EXISTS transactions (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    tx_number VARCHAR(32) NOT NULL,
    tx_date DATE NOT NULL,
    tx_type ENUM('income', 'expense', 'transfer') NOT NULL,
    fund_id BIGINT UNSIGNED NOT NULL,
    account_id BIGINT UNSIGNED NOT NULL,
    target_account_id BIGINT UNSIGNED NULL,
    category_id BIGINT UNSIGNED NULL,
    amount_idr BIGINT NOT NULL,
    description VARCHAR(255) NOT NULL,
    receipt_path VARCHAR(255) NULL,
    status ENUM('pending_approval', 'posted', 'reversed', 'rejected') NOT NULL DEFAULT 'posted',
    reversal_of_id BIGINT UNSIGNED NULL,
    created_by BIGINT UNSIGNED NOT NULL,
    approved_by BIGINT UNSIGNED NULL,
    approved_at DATETIME NULL,
    rejection_reason VARCHAR(255) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_tx_number (tx_number),
    UNIQUE KEY uk_tx_reversal_of (reversal_of_id),
    KEY idx_tx_period_status (tx_date, status, fund_id),
    KEY idx_tx_account (account_id, target_account_id, status),
    KEY idx_tx_created_by (created_by),
    CONSTRAINT fk_tx_fund
        FOREIGN KEY (fund_id) REFERENCES funds (id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tx_account
        FOREIGN KEY (account_id) REFERENCES accounts (id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tx_target_account
        FOREIGN KEY (target_account_id) REFERENCES accounts (id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tx_category
        FOREIGN KEY (category_id) REFERENCES categories (id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tx_reversal
        FOREIGN KEY (reversal_of_id) REFERENCES transactions (id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tx_created_by
        FOREIGN KEY (created_by) REFERENCES users (id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tx_approved_by
        FOREIGN KEY (approved_by) REFERENCES users (id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
