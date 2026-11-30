-- transactions/find_by_id.sql
SELECT
    t.*,
    f.name AS fund_name,
    f.code AS fund_code,
    f.is_restricted AS fund_is_restricted,
    a.name AS account_name,
    ta.name AS target_account_name,
    c.name AS category_name,
    uc.full_name AS created_by_name,
    ua.full_name AS approved_by_name
FROM transactions t
INNER JOIN funds f ON f.id = t.fund_id
INNER JOIN accounts a ON a.id = t.account_id
LEFT JOIN accounts ta ON ta.id = t.target_account_id
LEFT JOIN categories c ON c.id = t.category_id
INNER JOIN users uc ON uc.id = t.created_by
LEFT JOIN users ua ON ua.id = t.approved_by
WHERE t.id = %(id)s
LIMIT 1;
