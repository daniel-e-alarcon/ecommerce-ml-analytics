
WITH partitioned AS (
    SELECT
        CASE
            WHEN order_purchase_timestamp >= '2017-01-01'
             AND order_purchase_timestamp < '2018-05-01'
                THEN 'Training'
            WHEN order_purchase_timestamp >= '2018-05-01'
             AND order_purchase_timestamp < '2018-07-01'
                THEN 'Validation'
            WHEN order_purchase_timestamp >= '2018-07-01'
             AND order_purchase_timestamp < '2018-09-01'
                THEN 'Test'
        END AS partition,
        late_delivery,
        actual_delivery_date,
        order_purchase_timestamp
    FROM read_parquet('data/processed/eda_orders.parquet')
)
SELECT
    partition,
    COUNT(*) AS total_orders,
    SUM(late_delivery) AS late_orders,
    ROUND(100.0 * AVG(late_delivery), 2) AS late_pct,
    COUNT(*) FILTER (
        WHERE partition = 'Training'
          AND actual_delivery_date >= '2018-05-01'
    ) AS training_labels_unavailable_at_cutoff,
    COUNT(*) FILTER (
        WHERE partition = 'Validation'
          AND actual_delivery_date >= '2018-07-01'
    ) AS validation_labels_unavailable_at_cutoff
FROM partitioned
WHERE partition IS NOT NULL
GROUP BY partition
ORDER BY
    CASE partition
        WHEN 'Training' THEN 1
        WHEN 'Validation' THEN 2
        WHEN 'Test' THEN 3
    END;



SELECT
    CASE
        WHEN order_purchase_timestamp >= '2017-01-01'
         AND order_purchase_timestamp < '2018-05-01'
            THEN 'Training'
        WHEN order_purchase_timestamp >= '2018-05-01'
         AND order_purchase_timestamp < '2018-07-01'
            THEN 'Validation'
    END AS partition,

    COUNT(*) AS immature_orders,
    SUM(late_delivery) AS immature_late_orders,
    ROUND(100.0 * AVG(late_delivery), 2) AS immature_late_pct

FROM read_parquet('data/processed/eda_orders.parquet')

WHERE
    (order_purchase_timestamp >= '2017-01-01'
     AND order_purchase_timestamp < '2018-05-01'
     AND actual_delivery_date >= '2018-05-01')
    OR
    (order_purchase_timestamp >= '2018-05-01'
     AND order_purchase_timestamp < '2018-07-01'
     AND actual_delivery_date >= '2018-07-01')

GROUP BY partition
ORDER BY partition;



SELECT
    COUNT(*) AS training_orders,
    SUM(late_delivery) AS training_late_orders,
    ROUND(100.0 * AVG(late_delivery), 2) AS training_late_pct,
    COUNT(*) FILTER (
        WHERE actual_delivery_date >= DATE '2018-05-01'
    ) AS unresolved_at_may_cutoff
FROM read_parquet('data/processed/eda_orders.parquet')
WHERE order_purchase_timestamp >= TIMESTAMP '2017-01-01'
  AND order_purchase_timestamp < TIMESTAMP '2018-04-01';


SELECT
    COUNT(*) AS training_orders,
    SUM(late_delivery) AS late_orders,
    ROUND(100.0 * AVG(late_delivery), 2) AS late_pct,
    COUNT(*) FILTER (
        WHERE actual_delivery_date >= DATE '2018-05-01'
    ) AS unresolved_at_cutoff
FROM read_parquet('data/processed/eda_orders.parquet')
WHERE order_purchase_timestamp >= '2017-01-01'
  AND order_purchase_timestamp < '2018-03-01';
