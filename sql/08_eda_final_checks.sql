
SELECT
    COUNT(*) FILTER (
        WHERE missing_weight_items > 0
          AND missing_weight_items < item_count
    ) AS partially_observed_weight_orders,

    COUNT(*) FILTER (
        WHERE missing_dimension_items > 0
          AND missing_dimension_items < item_count
    ) AS partially_observed_volume_orders,

    COUNT(*) FILTER (
        WHERE total_item_weight_g = 0
    ) AS zero_weight_orders,

    COUNT(*) FILTER (
        WHERE total_freight = 0
    ) AS zero_freight_orders

FROM read_parquet('data/processed/eda_orders.parquet');
