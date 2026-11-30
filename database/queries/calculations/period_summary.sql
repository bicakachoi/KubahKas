-- calculations/period_summary.sql
-- Ringkasan mutasi bulanan per kantong dana (opening, in, out, closing)
SELECT
    f.id AS fund_id,
    f.code AS fund_code,
    f.name AS fund_name,
    COALESCE(SUM(CASE
        WHEN t.tx_date < %(start_date_open)s AND t.status IN ('posted', 'reversed') AND t.tx_type = 'income' THEN t.amount_idr
        WHEN t.tx_date < %(start_date_open2)s AND t.status IN ('posted', 'reversed') AND t.tx_type = 'expense' THEN -t.amount_idr
        ELSE 0
    END), 0) AS opening_balance,
    COALESCE(SUM(CASE
        WHEN t.tx_date BETWEEN %(start_date_in)s AND %(end_date_in)s AND t.status IN ('posted', 'reversed') AND t.tx_type = 'income' THEN t.amount_idr
        ELSE 0
    END), 0) AS total_in,
    COALESCE(SUM(CASE
        WHEN t.tx_date BETWEEN %(start_date_out)s AND %(end_date_out)s AND t.status IN ('posted', 'reversed') AND t.tx_type = 'expense' THEN t.amount_idr
        ELSE 0
    END), 0) AS total_out
FROM funds f
LEFT JOIN transactions t ON t.fund_id = f.id
WHERE f.is_active = 1
GROUP BY f.id, f.code, f.name
ORDER BY f.id ASC;
