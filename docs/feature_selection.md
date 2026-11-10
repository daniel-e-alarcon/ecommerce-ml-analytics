# Initial EDA feature selection — Olist late-delivery risk

**Status:** Agreed candidate families; individual model features remain provisional.  
**Basis:** Analytical Problem Definition (2026-10-30), raw manifest, data-quality report, and validation stages 3.1–3.7.  
**Unit:** One order (`order_id`). **Prediction time:** `order_purchase_timestamp` (order placement).  
**Provisional labeled population:** `order_status = 'delivered'`, with both actual and estimated delivery dates present (96,470 orders in the previous feasibility check). This is a retrospective selected population, not all incoming orders.

## Target and identifiers

`late_delivery = 1` when `CAST(order_delivered_customer_date AS DATE) > CAST(order_estimated_delivery_date AS DATE)`, otherwise 0. This is a **calendar-date** comparison, consistent with the earlier feasibility SQL. Keep `order_id` for joins and row-level checks, `order_purchase_timestamp` for chronology and temporal splits, and actual delivery date only for outcome construction. These are not automatically model inputs.

## Candidate feature families

| Family | Source columns (table) | Initial EDA fields / transformations | Domain rationale | Availability qualification |
|---|---|---|---|---|
| 1. Purchase timing | `order_purchase_timestamp` (`orders`) | `purchase_month`, `purchase_weekday`, `purchase_hour` | Seasonality and fulfillment workload | Known at purchase |
| 2. Delivery promise | `order_estimated_delivery_date`, `order_purchase_timestamp` (`orders`) | `promised_days` (date difference) | More generous deadlines may be easier to meet | **Assume, do not assert**, estimated date was already quoted at purchase; verify or qualify |
| 3. Geography | `customer_state` (`customers`); `seller_state` (`sellers`) | `customer_state`, `seller_state` for single-seller orders; seller-state diversity for multi-seller orders | Region and fulfillment route differences | Historical seller assignment at purchase not verified |
| 4. Geographic separation | Same state fields | `all_sellers_same_state`, `distinct_seller_states` | Cross-state movement can complicate logistics | State-level proxy only; **distance deferred**; multiple sellers handled explicitly |
| 5. Order size | `order_item_id`, `product_id`, `seller_id` (`order_items`) | `item_count`, `distinct_products`, `distinct_sellers` | More complex orders may be harder to fulfill | Item composition assumed available at placement |
| 6. Order value / freight | `price`, `freight_value` (`order_items`) | `total_item_price`, `total_freight` | Order economics and shipping requirements | Freight quote assumed available at placement; verify |
| 7. Product logistics | `product_weight_g`, `product_length_cm`, `product_height_cm`, `product_width_cm` (`products`) | `total_item_weight_g`, `max_item_weight_g`, `total_item_volume_cm3`; null flags | Heavy/bulky shipments may be harder to transport | Catalog values assumed available then; volume is item-level rectangular proxy, not actual parcel volume |
| 8. Product category | `product_category_name` (`products`) | `single_product_category` when unambiguous, `distinct_categories`, `has_missing_category` | Fulfillment practices may differ by category | Category values assumed stable/available then; multi-category orders must not be arbitrarily assigned one |
| 9. Payment method | `payment_type` (`order_payments`) | `has_boleto_payment` = any payment row with `payment_type = 'boleto'` | Boleto may require payment clearance before fulfillment | **Unverified at purchase**: dataset records payment method but not whether it was known at prediction time; indicator is **not measured clearance lag** |

## Explicit exclusions and deferrals

`order_delivered_customer_date` is used only for the target; `order_delivered_carrier_date`, `order_approved_at`, final `order_status`, review scores/text/timestamps, and actual post-purchase events are excluded from model inputs because of future-information leakage. `shipping_limit_date` is deferred pending evidence that it was fixed at purchase. Raw entity IDs are join keys, not default predictors. Product text lengths, photo counts, and payment installments/value are deferred for weaker immediate logistical rationale or ambiguous timing. Approximate customer–seller distance, historical seller performance, and advanced encodings are deferred until warranted by EDA.

## EDA and modeling safeguards

Aggregate items, products, sellers, and payments **separately to one row per order before joining**. Preserve nulls and missingness flags; do not silently convert missing product dimensions to zero. Use `seller_state` only where a unique seller state exists; otherwise retain diversity and same-state indicators. EDA may use the retrospective target to characterize patterns; model features must pass the stricter prediction-time availability test. Any supervised selection, encoding, or tuning must be learned on training data only, respecting the eventual temporal validation design.

**Next validation:** Confirm SQL output row count, unique `order_id`, label distribution, missingness, and multi-seller behavior against the earlier feasibility report. Revisit the assumptions about estimated delivery date, freight, payment method, and catalog snapshots before declaring the feature set deployable.
