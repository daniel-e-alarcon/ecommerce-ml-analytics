
-- Stage 3.3: Relational integrity
-- Olist Brazilian E-Commerce dataset
-- Run in DuckDB from the repository root.


-- 1. Load the nine CSV files as temporary views.

CREATE OR REPLACE TEMP VIEW orders AS
SELECT * FROM read_csv_auto('data/raw/olist_orders_dataset.csv');

CREATE OR REPLACE TEMP VIEW customers AS
SELECT * FROM read_csv_auto('data/raw/olist_customers_dataset.csv');

CREATE OR REPLACE TEMP VIEW items AS
SELECT * FROM read_csv_auto('data/raw/olist_order_items_dataset.csv');

CREATE OR REPLACE TEMP VIEW payments AS
SELECT * FROM read_csv_auto('data/raw/olist_order_payments_dataset.csv');

CREATE OR REPLACE TEMP VIEW reviews AS
SELECT * FROM read_csv_auto('data/raw/olist_order_reviews_dataset.csv');

CREATE OR REPLACE TEMP VIEW products AS
SELECT * FROM read_csv_auto('data/raw/olist_products_dataset.csv');

CREATE OR REPLACE TEMP VIEW sellers AS
SELECT * FROM read_csv_auto('data/raw/olist_sellers_dataset.csv');

CREATE OR REPLACE TEMP VIEW translations AS
SELECT * FROM read_csv_auto('data/raw/product_category_name_translation.csv');

CREATE OR REPLACE TEMP VIEW geolocation AS
SELECT * FROM read_csv_auto('data/raw/olist_geolocation_dataset.csv');


-- 2. Check all nine direct relationships.
-- EXISTS avoids multiplying rows when a key is repeated.

WITH relationship_checks AS (

    SELECT
        'orders -> customers' AS relationship,
        COUNT(*) AS total_records,
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM customers c
                WHERE c.customer_id = o.customer_id
            )
        ) AS matched_records
    FROM orders o

    UNION ALL

    SELECT
        'items -> orders',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM orders o
                WHERE o.order_id = i.order_id
            )
        )
    FROM items i

    UNION ALL

    SELECT
        'payments -> orders',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM orders o
                WHERE o.order_id = p.order_id
            )
        )
    FROM payments p

    UNION ALL

    SELECT
        'reviews -> orders',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM orders o
                WHERE o.order_id = r.order_id
            )
        )
    FROM reviews r

    UNION ALL

    SELECT
        'items -> products',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM products p
                WHERE p.product_id = i.product_id
            )
        )
    FROM items i

    UNION ALL

    SELECT
        'items -> sellers',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM sellers s
                WHERE s.seller_id = i.seller_id
            )
        )
    FROM items i

    UNION ALL

    SELECT
        'products -> translations',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM translations t
                WHERE t.product_category_name = p.product_category_name
            )
        )
    FROM products p

    UNION ALL

    SELECT
        'customers -> geolocation',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM geolocation g
                WHERE g.geolocation_zip_code_prefix =
                      c.customer_zip_code_prefix
            )
        )
    FROM customers c

    UNION ALL

    SELECT
        'sellers -> geolocation',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE EXISTS (
                SELECT 1 FROM geolocation g
                WHERE g.geolocation_zip_code_prefix =
                      s.seller_zip_code_prefix
            )
        )
    FROM sellers s
)

SELECT
    relationship,
    total_records,
    matched_records,
    total_records - matched_records AS unmatched_records,
    ROUND(
        100.0 * (total_records - matched_records)
        / NULLIF(total_records, 0),
        2
    ) AS unmatched_pct
FROM relationship_checks
ORDER BY relationship;


-- 3. Examine order-level cardinality.
-- Multiple items, payments or reviews per order are possible.

SELECT
    'items' AS child_table,
    COUNT(*) AS total_rows,
    COUNT(DISTINCT order_id) AS distinct_orders,
    COUNT(*) - COUNT(DISTINCT order_id) AS extra_rows_per_order
FROM items

UNION ALL

SELECT
    'payments',
    COUNT(*),
    COUNT(DISTINCT order_id),
    COUNT(*) - COUNT(DISTINCT order_id)
FROM payments

UNION ALL

SELECT
    'reviews',
    COUNT(*),
    COUNT(DISTINCT order_id),
    COUNT(*) - COUNT(DISTINCT order_id)
FROM reviews;


-- 4. Investigate repeated review identifiers.

SELECT
    COUNT(*) AS repeated_review_ids,
    COALESCE(
        SUM(record_count - 1), 0
    ) AS duplicate_review_id_occurrences,
    MAX(record_count) AS maximum_rows_per_review_id
FROM (
    SELECT
        review_id,
        COUNT(*) AS record_count
    FROM reviews
    GROUP BY review_id
    HAVING COUNT(*) > 1
);


-- 5. Examine geolocation ZIP-prefix cardinality.
-- ZIP prefixes are not unique identifiers.

SELECT
    SUM(rows_per_prefix) AS geolocation_rows,
    COUNT(*) AS distinct_zip_prefixes,
    MAX(rows_per_prefix) AS maximum_rows_per_prefix
FROM (
    SELECT
        geolocation_zip_code_prefix,
        COUNT(*) AS rows_per_prefix
    FROM geolocation
    GROUP BY geolocation_zip_code_prefix
);
