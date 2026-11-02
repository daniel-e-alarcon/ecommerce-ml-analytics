
-- Stage 3.6: Predictor feasibility
-- Candidate predictors for prediction at order placement

WITH orders AS (
    SELECT *
    FROM read_csv_auto('data/raw/olist_orders_dataset.csv')
),
customers AS (
    SELECT *
    FROM read_csv_auto('data/raw/olist_customers_dataset.csv')
),
items AS (
    SELECT *
    FROM read_csv_auto('data/raw/olist_order_items_dataset.csv')
),
products AS (
    SELECT *
    FROM read_csv_auto('data/raw/olist_products_dataset.csv')
),
order_features AS (
    SELECT
        o.order_id,
        o.order_purchase_timestamp,
        o.order_estimated_delivery_date,
        c.customer_state,
        c.customer_zip_code_prefix,
        COUNT(i.order_item_id) AS item_count,
        SUM(i.price) AS item_total_price,
        SUM(i.freight_value) AS total_freight,
        COUNT(*) FILTER (
            WHERE p.product_category_name IS NULL
        ) AS items_missing_category,
        COUNT(*) FILTER (
            WHERE p.product_weight_g IS NULL
        ) AS items_missing_weight
    FROM orders o
    LEFT JOIN customers c
        ON o.customer_id = c.customer_id
    LEFT JOIN items i
        ON o.order_id = i.order_id
    LEFT JOIN products p
        ON i.product_id = p.product_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
    GROUP BY
        o.order_id,
        o.order_purchase_timestamp,
        o.order_estimated_delivery_date,
        c.customer_state,
        c.customer_zip_code_prefix
)
SELECT
    COUNT(*) AS eligible_orders,
    COUNT(DISTINCT order_id) AS distinct_orders,
    COUNT(*) FILTER (
        WHERE customer_state IS NULL
    ) AS missing_customer_state,
    COUNT(*) FILTER (
        WHERE customer_zip_code_prefix IS NULL
    ) AS missing_customer_zip,
    COUNT(*) FILTER (
        WHERE item_count = 0
    ) AS orders_without_items,
    COUNT(*) FILTER (
        WHERE item_total_price IS NULL
    ) AS missing_item_total_price,
    COUNT(*) FILTER (
        WHERE total_freight IS NULL
    ) AS missing_total_freight,
    COUNT(*) FILTER (
        WHERE items_missing_category > 0
    ) AS orders_with_missing_category,
    COUNT(*) FILTER (
        WHERE items_missing_weight > 0
    ) AS orders_with_missing_weight,
    MIN(item_count) AS minimum_items_per_order,
    MAX(item_count) AS maximum_items_per_order
FROM order_features;
