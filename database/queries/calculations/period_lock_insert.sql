-- calculations/period_lock_insert.sql
INSERT INTO period_locks (
    period_ym,
    fund_id,
    opening_balance,
    total_in,
    total_out,
    closing_balance,
    physical_cash_counted,
    bank_statement_balance,
    discrepancy_idr,
    notes,
    locked_by
) VALUES (
    %(period_ym)s,
    %(fund_id)s,
    %(opening_balance)s,
    %(total_in)s,
    %(total_out)s,
    %(closing_balance)s,
    %(physical_cash_counted)s,
    %(bank_statement_balance)s,
    %(discrepancy_idr)s,
    %(notes)s,
    %(locked_by)s
);
