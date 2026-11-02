
-- Stage 3.5: Target feasibility
-- Provisional outcome: late delivery among completed orders

WITH orders AS (
    SELECT *
    FROM read_csv_auto('data/raw/olist_orders_dataset.csv')
),

eligible_orders AS (
    SELECT
        order_id,
        order_purchase_timestamp,
        CAST(order_delivered_customer_date AS DATE)
            AS actual_delivery_date,
        CAST(order_estimated_delivery_date AS DATE)
            AS estimated_delivery_date
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL
),

labeled_orders AS (
    SELECT
        *,
        CASE
            WHEN actual_delivery_date > estimated_delivery_date
            THEN 1
            ELSE 0
        END AS is_late
    FROM eligible_orders
)

SELECT
    (SELECT COUNT(*) FROM orders) AS total_orders,
    (SELECT COUNT(*) FROM orders
     WHERE order_status = 'delivered') AS delivered_orders,
    COUNT(*) AS eligible_orders,
    (SELECT COUNT(*) FROM orders) - COUNT(*)
        AS excluded_orders,
    COUNT(*) FILTER (WHERE is_late = 1) AS late_orders,
    COUNT(*) FILTER (WHERE is_late = 0) AS on_time_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_late = 1)
        / NULLIF(COUNT(*), 0), 2
    ) AS late_percentage,
    MIN(order_purchase_timestamp) AS earliest_eligible_purchase,
    MAX(order_purchase_timestamp) AS latest_eligible_purchase
FROM labeled_orders;
