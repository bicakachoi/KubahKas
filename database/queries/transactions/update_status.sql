-- transactions/update_status.sql
UPDATE transactions
SET
    status = %(status)s,
    approved_by = %(approved_by)s,
    approved_at = %(approved_at)s,
    rejection_reason = %(rejection_reason)s
WHERE id = %(id)s;
