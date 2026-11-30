-- calculations/fund_balance_by_id.sql
SELECT
    f.id,
    f.code,
    f.name,
    f.is_restricted,
    f.target_amount,
    COALESCE(SUM(CASE
        WHEN t.status IN ('posted', 'reversed') AND t.tx_type = 'income' THEN t.amount_idr
        WHEN t.status IN ('posted', 'reversed') AND t.tx_type = 'expense' THEN -t.amount_idr
        ELSE 0
    END), 0) AS current_balance
FROM funds f
LEFT JOIN transactions t ON t.fund_id = f.id
WHERE f.id = %(fund_id)s
GROUP BY f.id, f.code, f.name, f.is_restricted, f.target_amount
LIMIT 1;
