
-- Stage 3.4: Temporal integrity
-- Focus: timestamps relevant to late-delivery prediction

WITH orders AS (
    SELECT *
    FROM read_csv_auto('data/raw/olist_orders_dataset.csv')
)

SELECT
    CASE
        WHEN GROUPING(order_status) = 1 THEN 'ALL ORDERS'
        ELSE order_status
    END AS order_status,

    COUNT(*) AS total_orders,

    MIN(order_purchase_timestamp) AS earliest_purchase,
    MAX(order_purchase_timestamp) AS latest_purchase,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date IS NULL
    ) AS missing_delivery_dates,

    COUNT(*) FILTER (
        WHERE order_status = 'delivered'
          AND order_delivered_customer_date IS NULL
    ) AS delivered_status_missing_date,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date < order_purchase_timestamp
    ) AS delivered_before_purchase,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date < order_delivered_carrier_date
    ) AS delivered_before_carrier,

    COUNT(*) FILTER (
        WHERE order_estimated_delivery_date < order_purchase_timestamp
    ) AS estimated_before_purchase,

    COUNT(*) FILTER (
        WHERE order_approved_at < order_purchase_timestamp
    ) AS approved_before_purchase

FROM orders

GROUP BY ROLLUP(order_status)
ORDER BY GROUPING(order_status), order_status;
