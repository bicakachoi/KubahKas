-- master/categories_active.sql
SELECT id, parent_id, default_fund_id, tx_type, name
FROM categories
WHERE is_active = 1
ORDER BY tx_type ASC, name ASC;
