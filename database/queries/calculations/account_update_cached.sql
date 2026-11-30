-- calculations/account_update_cached.sql
UPDATE accounts
SET cached_balance = cached_balance + %(delta_idr)s
WHERE id = %(account_id)s;
