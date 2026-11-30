-- calculations/period_locks_list.sql
SELECT
    pl.*,
    f.code AS fund_code,
    f.name AS fund_name,
    u.full_name AS locked_by_name
FROM period_locks pl
INNER JOIN funds f ON f.id = pl.fund_id
INNER JOIN users u ON u.id = pl.locked_by
ORDER BY pl.period_ym DESC, f.id ASC;
