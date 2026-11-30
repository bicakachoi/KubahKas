-- transactions/count_by_date_prefix.sql
SELECT COUNT(*) AS total_count
FROM transactions
WHERE tx_number LIKE %(prefix)s;
