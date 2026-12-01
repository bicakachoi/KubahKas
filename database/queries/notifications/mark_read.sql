-- notifications/mark_read.sql
UPDATE notifications
SET is_read = 1
WHERE id = %(id)s
  AND (
      recipient_user_id = %(user_id)s
      OR (recipient_user_id IS NULL AND recipient_role = %(role)s)
  );
