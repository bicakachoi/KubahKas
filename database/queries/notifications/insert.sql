-- notifications/insert.sql
INSERT INTO notifications (
    recipient_user_id,
    recipient_role,
    event_code,
    title,
    body,
    target_url,
    severity
) VALUES (
    %(recipient_user_id)s,
    %(recipient_role)s,
    %(event_code)s,
    %(title)s,
    %(body)s,
    %(target_url)s,
    %(severity)s
);
