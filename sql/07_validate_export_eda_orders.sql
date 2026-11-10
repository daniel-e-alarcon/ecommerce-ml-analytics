-- Olist order-level EDA table. Run in DuckDB from the repository root.
-- Assumes the nine original CSV files are in data/raw/ (adjust paths if different).
-- This creates a TEMP VIEW; no source CSV is modified.
-- Historical feature availability is NOT established by this query.

CREATE OR REPLACE TEMP VIEW eda_orders AS
WITH
orders AS (
    SELECT order_id, customer_id, order_status,
           TRY_CAST(order_purchase_timestamp AS TIMESTAMP) AS purchased_at,
           TRY_CAST(order_delivered_customer_date AS TIMESTAMP) AS delivered_at,
           TRY_CAST(order_estimated_delivery_date AS TIMESTAMP) AS estimated_at
    FROM read_csv_auto('data/raw/olist_orders_dataset.csv')
),
customers AS (
    SELECT customer_id, customer_state
    FROM read_csv_auto('data/raw/olist_customers_dataset.csv')
),
items AS (
    SELECT order_id, order_item_id, product_id, seller_id,
           TRY_CAST(price AS DOUBLE) AS price,
           TRY_CAST(freight_value AS DOUBLE) AS freight_value
    FROM read_csv_auto('data/raw/olist_order_items_dataset.csv')
),
products AS (
    SELECT product_id, product_category_name,
           TRY_CAST(product_weight_g AS DOUBLE) AS weight_g,
           TRY_CAST(product_length_cm AS DOUBLE) AS length_cm,
           TRY_CAST(product_height_cm AS DOUBLE) AS height_cm,
           TRY_CAST(product_width_cm AS DOUBLE) AS width_cm
    FROM read_csv_auto('data/raw/olist_products_dataset.csv')
),
sellers AS (
    SELECT seller_id, seller_state
    FROM read_csv_auto('data/raw/olist_sellers_dataset.csv')
),
payments AS (
    SELECT order_id, payment_type
    FROM read_csv_auto('data/raw/olist_order_payments_dataset.csv')
),
item_agg AS (
    SELECT i.order_id,
           COUNT(*) AS item_count,
           COUNT(DISTINCT i.product_id) AS distinct_products,
           COUNT(DISTINCT i.seller_id) AS distinct_sellers,
           SUM(i.price) AS total_item_price,
           SUM(i.freight_value) AS total_freight,
           SUM(p.weight_g) AS total_item_weight_g,
           MAX(p.weight_g) AS max_item_weight_g,
           SUM(p.length_cm * p.height_cm * p.width_cm) AS total_item_volume_cm3,
           COUNT(*) FILTER (WHERE p.weight_g IS NULL) AS missing_weight_items,
           COUNT(*) FILTER (WHERE p.length_cm IS NULL OR p.height_cm IS NULL OR p.width_cm IS NULL) AS missing_dimension_items,
           COUNT(DISTINCT p.product_category_name) AS distinct_categories,
           COUNT(*) FILTER (WHERE p.product_category_name IS NULL) AS missing_category_items,
           CASE WHEN COUNT(DISTINCT p.product_category_name) = 1
                     AND COUNT(*) FILTER (WHERE p.product_category_name IS NULL) = 0
                THEN MIN(p.product_category_name) ELSE NULL END AS single_product_category,
           COUNT(DISTINCT s.seller_state) AS distinct_seller_states,
           CASE WHEN COUNT(DISTINCT s.seller_state) = 1
                     AND COUNT(*) FILTER (WHERE s.seller_state IS NULL) = 0
                THEN MIN(s.seller_state) ELSE NULL END AS single_seller_state,
           COUNT(*) FILTER (WHERE s.seller_state IS NULL) AS missing_seller_state_items
    FROM items i
    LEFT JOIN products p ON i.product_id = p.product_id
    LEFT JOIN sellers s ON i.seller_id = s.seller_id
    GROUP BY i.order_id
),
-- Evaluate cross-state relationship for EACH item, then collapse to order.
state_agg AS (
    SELECT i.order_id,
           BOOL_AND(s.seller_state = c.customer_state) AS all_sellers_same_state
    FROM items i
    JOIN orders o ON o.order_id = i.order_id
    LEFT JOIN customers c ON o.customer_id = c.customer_id
    LEFT JOIN sellers s ON i.seller_id = s.seller_id
    GROUP BY i.order_id
),
payment_agg AS (
    SELECT order_id,
           BOOL_OR(payment_type = 'boleto') AS has_boleto_payment
    FROM payments
    GROUP BY order_id
)
SELECT o.order_id, o.purchased_at AS order_purchase_timestamp,
       CAST(o.delivered_at AS DATE) AS actual_delivery_date,
       CAST(o.estimated_at AS DATE) AS estimated_delivery_date,
       CASE WHEN CAST(o.delivered_at AS DATE) > CAST(o.estimated_at AS DATE)
            THEN 1 ELSE 0 END AS late_delivery,
       EXTRACT(MONTH FROM o.purchased_at) AS purchase_month,
       EXTRACT(DOW FROM o.purchased_at) AS purchase_weekday,
       EXTRACT(HOUR FROM o.purchased_at) AS purchase_hour,
       DATE_DIFF('day', CAST(o.purchased_at AS DATE), CAST(o.estimated_at AS DATE)) AS promised_days,
       c.customer_state,
       a.single_seller_state AS seller_state,
       a.distinct_seller_states,
       st.all_sellers_same_state,
       a.item_count, a.distinct_products, a.distinct_sellers,
       a.total_item_price, a.total_freight,
       a.total_item_weight_g, a.max_item_weight_g, a.total_item_volume_cm3,
       a.missing_weight_items, a.missing_dimension_items,
       a.single_product_category, a.distinct_categories, a.missing_category_items,
       a.missing_seller_state_items,
       pay.has_boleto_payment
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN item_agg a ON o.order_id = a.order_id
LEFT JOIN state_agg st ON o.order_id = st.order_id
LEFT JOIN payment_agg pay ON o.order_id = pay.order_id
WHERE o.order_status = 'delivered'
  AND o.delivered_at IS NOT NULL
  AND o.estimated_at IS NOT NULL;


-- Stage 1: Report diagnostic counts. Missingness is not automatically an error.
CREATE OR REPLACE TEMP VIEW eda_validation AS
SELECT
    COUNT(*) AS n_orders,
    COUNT(DISTINCT order_id) AS distinct_orders,
    COUNT(*) FILTER (WHERE order_id IS NULL) AS null_order_ids,
    COUNT(*) FILTER (WHERE late_delivery = 1) AS late_orders,
    COUNT(*) FILTER (WHERE late_delivery IS NULL OR late_delivery NOT IN (0,1)) AS invalid_targets,
    COUNT(*) FILTER (WHERE order_purchase_timestamp IS NULL OR actual_delivery_date IS NULL OR estimated_delivery_date IS NULL) AS missing_required_dates,
    COUNT(*) FILTER (WHERE promised_days IS NULL OR promised_days < 0) AS invalid_promise_days,
    COUNT(*) FILTER (WHERE purchase_month NOT BETWEEN 1 AND 12 OR purchase_month IS NULL OR purchase_weekday NOT BETWEEN 0 AND 6 OR purchase_weekday IS NULL OR purchase_hour NOT BETWEEN 0 AND 23 OR purchase_hour IS NULL) AS invalid_purchase_components,
    COUNT(*) FILTER (WHERE customer_state IS NULL) AS missing_customer_state,
    COUNT(*) FILTER (WHERE item_count IS NULL OR item_count < 1 OR distinct_products IS NULL OR distinct_products < 1 OR distinct_products > item_count OR distinct_sellers IS NULL OR distinct_sellers < 1 OR distinct_sellers > item_count OR distinct_categories > item_count OR distinct_seller_states > distinct_sellers) AS invalid_item_counts,
    COUNT(*) FILTER (WHERE total_item_price IS NULL OR total_item_price < 0 OR total_freight IS NULL OR total_freight < 0 OR total_item_weight_g < 0 OR max_item_weight_g < 0 OR total_item_volume_cm3 < 0) AS invalid_numeric_values,
    COUNT(*) FILTER (WHERE missing_weight_items < 0 OR missing_weight_items > item_count OR missing_dimension_items < 0 OR missing_dimension_items > item_count OR missing_category_items < 0 OR missing_category_items > item_count OR missing_seller_state_items < 0 OR missing_seller_state_items > item_count) AS invalid_missing_counts,
    COUNT(*) FILTER (WHERE missing_weight_items = 0 AND (total_item_weight_g IS NULL OR max_item_weight_g IS NULL)) AS unexpected_missing_weight,
    COUNT(*) FILTER (WHERE missing_dimension_items = 0 AND total_item_volume_cm3 IS NULL) AS unexpected_missing_volume,
    COUNT(*) FILTER (WHERE seller_state IS NULL) AS no_single_seller_state,
    COUNT(*) FILTER (WHERE seller_state IS NULL AND distinct_seller_states <= 1 AND missing_seller_state_items = 0) AS unexpected_missing_seller_state,
    COUNT(*) FILTER (WHERE has_boleto_payment IS NULL) AS missing_payment_indicator,
    COUNT(*) FILTER (WHERE has_boleto_payment IS NULL AND order_id IN (SELECT order_id FROM read_csv_auto('data/raw/olist_order_payments_dataset.csv'))) AS payment_rows_with_unknown_boleto
FROM eda_orders;

SELECT *, ROUND(100.0 * late_orders / NULLIF(n_orders, 0), 2) AS late_pct
FROM eda_validation;

-- Inspect specific exceptions (may return zero rows).
SELECT order_id, has_boleto_payment, item_count, distinct_sellers,
       distinct_seller_states, seller_state, missing_seller_state_items,
       all_sellers_same_state
FROM eda_orders
WHERE has_boleto_payment IS NULL OR seller_state IS NULL
ORDER BY has_boleto_payment NULLS FIRST, order_id;

-- Column-level summary including null percentages and numerical ranges.
SUMMARIZE SELECT * FROM eda_orders;

-- Stage 2: Gate export on essential structural and logical checks.
-- Intentional failure with an informative message if a critical check fails.
CREATE OR REPLACE TEMP VIEW eda_export_gate AS
SELECT CASE WHEN
    n_orders = 96470
    AND distinct_orders = n_orders
    AND null_order_ids = 0
    AND late_orders = 6534
    AND invalid_targets = 0
    AND missing_required_dates = 0
    AND invalid_promise_days = 0
    AND invalid_purchase_components = 0
    AND missing_customer_state = 0
    AND invalid_item_counts = 0
    AND invalid_numeric_values = 0
    AND invalid_missing_counts = 0
    AND unexpected_missing_weight = 0
    AND unexpected_missing_volume = 0
    AND unexpected_missing_seller_state = 0
    AND payment_rows_with_unknown_boleto = 0
THEN TRUE ELSE error('EDA validation failed: inspect eda_validation before exporting') END AS passed
FROM eda_validation;


-- The CROSS JOIN and WHERE enforce the gate before writing the dataset.
-- Run the entire script, not just a selected path or final statement.
COPY (
    SELECT e.* FROM eda_orders e
    CROSS JOIN eda_export_gate g
    WHERE g.passed
) TO 'data/processed/eda_orders.parquet'
(FORMAT PARQUET, COMPRESSION ZSTD);


-- COPY above creates data/processed/eda_orders.parquet.
-- The output is deliberately not read back here: some VS Code SQL extensions
-- inspect read_parquet() before executing COPY and report a missing-file error.
-- After running, verify that the file exists in the VS Code Explorer.
