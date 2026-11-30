-- calculations/period_lock_check.sql
SELECT COUNT(*) AS lock_count
FROM period_locks
WHERE period_ym = %(period_ym)s
  AND fund_id = %(fund_id)s;
