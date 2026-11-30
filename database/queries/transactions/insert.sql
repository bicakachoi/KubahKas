-- transactions/insert.sql
INSERT INTO transactions (
    tx_number,
    tx_date,
    tx_type,
    fund_id,
    account_id,
    target_account_id,
    category_id,
    amount_idr,
    description,
    receipt_path,
    status,
    reversal_of_id,
    created_by,
    approved_by,
    approved_at
) VALUES (
    %(tx_number)s,
    %(tx_date)s,
    %(tx_type)s,
    %(fund_id)s,
    %(account_id)s,
    %(target_account_id)s,
    %(category_id)s,
    %(amount_idr)s,
    %(description)s,
    %(receipt_path)s,
    %(status)s,
    %(reversal_of_id)s,
    %(created_by)s,
    %(approved_by)s,
    %(approved_at)s
);
