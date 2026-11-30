-- reports/public_summary.sql
-- Agregat aman untuk papan transparansi jamaah tanpa data sensitif donatur
SELECT
    COALESCE(SUM(CASE
        WHEN t.tx_date BETWEEN %(week_start_in)s AND %(week_end_in)s AND t.tx_type = 'income' THEN t.amount_idr
        ELSE 0
    END), 0) AS weekly_income,
    COALESCE(SUM(CASE
        WHEN t.tx_date BETWEEN %(week_start_out)s AND %(week_end_out)s AND t.tx_type = 'expense' THEN t.amount_idr
        ELSE 0
    END), 0) AS weekly_expense
FROM transactions t
WHERE t.status IN ('posted', 'reversed');
