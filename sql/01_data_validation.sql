-- Inspect the inferred schema of the orders table.
DESCRIBE
SELECT *
FROM read_csv_auto('data/raw/olist_orders_dataset.csv');

-- Check whether order_id uniquely identifies each row.
SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT order_id) AS unique_orders,
    COUNT(order_id) - COUNT(DISTINCT order_id) AS duplicate_count,
    COUNT(*) FILTER (WHERE order_id IS NULL) AS missing_order_ids
FROM read_csv_auto('data/raw/olist_orders_dataset.csv');