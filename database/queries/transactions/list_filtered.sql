-- transactions/list_filtered.sql
SELECT
    t.id,
    t.tx_number,
    t.tx_date,
    t.tx_type,
    t.fund_id,
    f.code AS fund_code,
    f.name AS fund_name,
    t.account_id,
    a.name AS account_name,
    t.target_account_id,
    ta.name AS target_account_name,
    t.category_id,
    c.name AS category_name,
    t.amount_idr,
    t.description,
    t.receipt_path,
    t.status,
    t.reversal_of_id,
    t.created_by,
    uc.full_name AS created_by_name,
    t.approved_by,
    ua.full_name AS approved_by_name,
    t.created_at
FROM transactions t
INNER JOIN funds f ON f.id = t.fund_id
INNER JOIN accounts a ON a.id = t.account_id
LEFT JOIN accounts ta ON ta.id = t.target_account_id
LEFT JOIN categories c ON c.id = t.category_id
INNER JOIN users uc ON uc.id = t.created_by
LEFT JOIN users ua ON ua.id = t.approved_by
WHERE (%(all_types)s = 1 OR t.tx_type = %(tx_type)s)
  AND (%(all_funds)s = 1 OR t.fund_id = %(fund_id)s)
  AND (%(all_statuses)s = 1 OR t.status = %(status)s)
  AND (%(all_date_from)s = 1 OR t.tx_date >= %(date_from)s)
  AND (%(all_date_to)s = 1 OR t.tx_date <= %(date_to)s)
ORDER BY t.tx_date DESC, t.id DESC
LIMIT %(limit_rows)s;
