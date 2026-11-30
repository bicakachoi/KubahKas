-- calculations/account_balances.sql
-- Menghitung saldo terhitung tiap akun dari ledger dan membandingkannya dengan cached_balance
SELECT
    a.id,
    a.name,
    a.account_type,
    a.account_number,
    a.cached_balance,
    COALESCE((
        SELECT SUM(CASE
            WHEN t.tx_type = 'income' AND t.account_id = a.id THEN t.amount_idr
            WHEN t.tx_type = 'expense' AND t.account_id = a.id THEN -t.amount_idr
            WHEN t.tx_type = 'transfer' AND t.account_id = a.id THEN -t.amount_idr
            WHEN t.tx_type = 'transfer' AND t.target_account_id = a.id THEN t.amount_idr
            ELSE 0
        END)
        FROM transactions t
        WHERE t.status IN ('posted', 'reversed')
          AND (t.account_id = a.id OR t.target_account_id = a.id)
    ), 0) AS ledger_balance
FROM accounts a
WHERE a.is_active = 1
ORDER BY a.id ASC;
