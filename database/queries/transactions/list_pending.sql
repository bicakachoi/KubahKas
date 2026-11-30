-- transactions/list_pending.sql
SELECT
    t.id,
    t.tx_number,
    t.tx_date,
    t.tx_type,
    f.name AS fund_name,
    a.name AS account_name,
    c.name AS category_name,
    t.amount_idr,
    t.description,
    t.receipt_path,
    uc.full_name AS created_by_name,
    t.created_at
FROM transactions t
INNER JOIN funds f ON f.id = t.fund_id
INNER JOIN accounts a ON a.id = t.account_id
LEFT JOIN categories c ON c.id = t.category_id
INNER JOIN users uc ON uc.id = t.created_by
WHERE t.status = 'pending_approval'
ORDER BY t.tx_date ASC, t.id ASC;
