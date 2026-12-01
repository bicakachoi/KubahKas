-- audit/count_filtered.sql
SELECT COUNT(*) AS cnt
FROM audit_logs al
LEFT JOIN users u ON u.id = al.actor_id
WHERE (%(all_q)s = 1
    OR al.action LIKE %(q_like)s
    OR al.entity_table LIKE %(q_like)s
    OR al.ip_address LIKE %(q_like)s
    OR COALESCE(u.full_name, '') LIKE %(q_like)s)
  AND (%(all_cat)s = 1 OR al.action LIKE %(cat_like)s);
