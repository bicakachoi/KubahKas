-- auth/find_user_by_email.sql
SELECT id, full_name, email, password_hash, role, is_active
FROM users
WHERE email = %(email)s
LIMIT 1;
