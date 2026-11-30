-- calculations/fund_balances.sql
-- Menghitung saldo real-time tiap kantong dana dari transaksi berstatus posted dan reversed
-- Catatan: tx_type = 'transfer' mengecualikan pemindahan antar akun dari mutasi kantong dana

SELECT
    f.id,
    f.code,
    f.name,
    f.description,
    f.is_restricted,
    f.target_amount,
    COALESCE(SUM(CASE
        WHEN t.status IN ('posted', 'reversed') AND t.tx_type = 'income' THEN t.amount_idr
        ELSE 0
    END), 0) AS total_in,
    COALESCE(SUM(CASE
        WHEN t.status IN ('posted', 'reversed') AND t.tx_type = 'expense' THEN t.amount_idr
        ELSE 0
    END), 0) AS total_out,
    COALESCE(SUM(CASE
        WHEN t.status IN ('posted', 'reversed') AND t.tx_type = 'income' THEN t.amount_idr
        WHEN t.status IN ('posted', 'reversed') AND t.tx_type = 'expense' THEN -t.amount_idr
        ELSE 0
    END), 0) AS current_balance
FROM funds f
LEFT JOIN transactions t ON t.fund_id = f.id
WHERE f.is_active = 1
GROUP BY f.id, f.code, f.name, f.description, f.is_restricted, f.target_amount
ORDER BY f.id ASC;
