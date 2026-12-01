-- notifications/list_for_user.sql
SELECT
    id,
    recipient_user_id,
    recipient_role,
    event_code,
    title,
    body,
    target_url,
    severity,
    is_read,
    created_at
FROM notifications
WHERE recipient_user_id = %(user_id)s
   OR (recipient_user_id IS NULL AND recipient_role = %(role)s)
ORDER BY id DESC
LIMIT %(limit_rows)s;
