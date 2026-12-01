-- audit/list_paginated.sql
SELECT
    al.id,
    al.action,
    al.entity_table,
    al.entity_id,
    al.ip_address,
    al.created_at,
    u.full_name AS actor_name
FROM audit_logs al
LEFT JOIN users u ON u.id = al.actor_id
WHERE (%(all_q)s = 1
    OR al.action LIKE %(q_like)s
    OR al.entity_table LIKE %(q_like)s
    OR al.ip_address LIKE %(q_like)s
    OR COALESCE(u.full_name, '') LIKE %(q_like)s)
  AND (%(all_cat)s = 1 OR al.action LIKE %(cat_like)s)
ORDER BY al.id DESC
LIMIT %(limit_rows)s OFFSET %(offset_rows)s;
