-- audit/list_recent.sql
SELECT
    al.id,
    al.action,
    al.entity_table,
    al.entity_id,
    al.payload_before,
    al.payload_after,
    al.ip_address,
    al.created_at,
    u.full_name AS actor_name,
    u.role AS actor_role
FROM audit_logs al
LEFT JOIN users u ON u.id = al.actor_id
ORDER BY al.id DESC
LIMIT %(limit_rows)s;
