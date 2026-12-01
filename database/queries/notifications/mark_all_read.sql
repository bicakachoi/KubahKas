-- notifications/mark_all_read.sql
UPDATE notifications
SET is_read = 1
WHERE is_read = 0
  AND (
      recipient_user_id = %(user_id)s
      OR (recipient_user_id IS NULL AND recipient_role = %(role)s)
  );
