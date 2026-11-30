-- reports/monthly_cashflow.sql
-- Rekap arus kas bulanan dikelompokkan berdasarkan kategori dan tipe transaksi
SELECT
    t.tx_type,
    f.name AS fund_name,
    COALESCE(c.name, 'Tanpa Kategori') AS category_name,
    COUNT(t.id) AS tx_count,
    COALESCE(SUM(t.amount_idr), 0) AS total_amount
FROM transactions t
INNER JOIN funds f ON f.id = t.fund_id
LEFT JOIN categories c ON c.id = t.category_id
WHERE t.status IN ('posted', 'reversed')
  AND t.tx_type IN ('income', 'expense')
  AND t.tx_date BETWEEN %(date_from)s AND %(date_to)s
GROUP BY t.tx_type, f.name, c.name
ORDER BY t.tx_type ASC, total_amount DESC;
