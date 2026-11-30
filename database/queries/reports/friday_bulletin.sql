-- reports/friday_bulletin.sql
-- Mengambil transaksi pemasukan dan pengeluaran terposting pada rentang pekan Jumat
SELECT
    t.tx_number,
    t.tx_date,
    t.tx_type,
    f.name AS fund_name,
    c.name AS category_name,
    t.description,
    t.amount_idr
FROM transactions t
INNER JOIN funds f ON f.id = t.fund_id
LEFT JOIN categories c ON c.id = t.category_id
WHERE t.status IN ('posted', 'reversed')
  AND t.tx_type IN ('income', 'expense')
  AND t.tx_date BETWEEN %(date_from)s AND %(date_to)s
ORDER BY t.tx_type ASC, t.tx_date ASC, t.id ASC;
