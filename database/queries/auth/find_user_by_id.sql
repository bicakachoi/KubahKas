-- auth/find_user_by_id.sql
SELECT id, full_name, email, role, is_active
FROM users
WHERE id = %(id)s
LIMIT 1;
