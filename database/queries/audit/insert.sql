-- audit/insert.sql
INSERT INTO audit_logs (
    actor_id,
    action,
    entity_table,
    entity_id,
    payload_before,
    payload_after,
    ip_address
) VALUES (
    %(actor_id)s,
    %(action)s,
    %(entity_table)s,
    %(entity_id)s,
    %(payload_before)s,
    %(payload_after)s,
    %(ip_address)s
);
