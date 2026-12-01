-- 008_notifications.sql
-- Tabel notifikasi terpadu per stakeholder (Ketua Takmir, Sekretaris, Jamaah)

CREATE TABLE IF NOT EXISTS notifications (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    recipient_user_id BIGINT UNSIGNED NULL,
    recipient_role VARCHAR(32) NULL,
    event_code VARCHAR(64) NOT NULL,
    title VARCHAR(160) NOT NULL,
    body TEXT NOT NULL,
    target_url VARCHAR(255) NOT NULL DEFAULT '/',
    severity ENUM('info', 'warning', 'critical') NOT NULL DEFAULT 'info',
    is_read TINYINT(1) NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_notif_user_read (recipient_user_id, is_read, id),
    KEY idx_notif_role_read (recipient_role, is_read, id),
    CONSTRAINT fk_notif_user
        FOREIGN KEY (recipient_user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
