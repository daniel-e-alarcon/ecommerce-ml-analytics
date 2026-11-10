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

-- Verification: compare to previous feasibility result (96,470 orders; 6,534 late).
SELECT COUNT(*) AS n_orders,
       COUNT(DISTINCT order_id) AS distinct_orders,
       SUM(late_delivery) AS late_orders,
       ROUND(100.0 * AVG(late_delivery), 2) AS late_pct,
       COUNT(*) FILTER (WHERE has_boleto_payment IS NULL) AS missing_payment_indicator,
       COUNT(*) FILTER (WHERE seller_state IS NULL) AS no_single_seller_state
FROM eda_orders;



SELECT *
FROM eda_orders
LIMIT 10;


-- Inspect EDA table columns and data types
DESCRIBE SELECT * FROM eda_orders;
