# Initial EDA feature selection — Olist late-delivery risk

> **Status update — 1 December 2026:** Historical feature-design record. The initial 23 candidate predictors and provisional decisions below describe the development stage. Version 1 ultimately uses 19 predictors; see the [README](../README.md) and [progress log](project_progress.md). SQL 07 is the canonical dataset export script.

**Status:** EDA columns constructed in SQL; candidate model features remain provisional. Documentation audited against `06_build_eda_orders.sql` and `07_validate_export_eda_orders.sql` on 2026-11-12. No model feature set is finalized.  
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
| 7. Product logistics | `product_weight_g`, `product_length_cm`, `product_height_cm`, `product_width_cm` (`products`) | `total_item_weight_g`, `max_item_weight_g`, `total_item_volume_cm3`; per-order missing-item counts | Heavy/bulky shipments may be harder to transport | Catalog values assumed available then; volume is item-level rectangular proxy, not actual parcel volume |
| 8. Product category | `product_category_name` (`products`) | `single_product_category` when unambiguous, `distinct_categories`, `missing_category_items` | Fulfillment practices may differ by category | Category values assumed stable/available then; multi-category orders must not be arbitrarily assigned one |
| 9. Payment method | `payment_type` (`order_payments`) | `has_boleto_payment` = any payment row with `payment_type = 'boleto'` | Boleto may require payment clearance before fulfillment | **Unverified at purchase**: dataset records payment method but not whether it was known at prediction time; indicator is **not measured clearance lag** |

## Explicit exclusions and deferrals

`order_delivered_customer_date` is used only for the target; `order_delivered_carrier_date`, `order_approved_at`, final `order_status`, review scores/text/timestamps, and actual post-purchase events are excluded from model inputs because of future-information leakage. `shipping_limit_date` is deferred pending evidence that it was fixed at purchase. Raw entity IDs are join keys, not default predictors. Product text lengths, photo counts, and payment installments/value are deferred for weaker immediate logistical rationale or ambiguous timing. Approximate customer–seller distance, historical seller performance, and advanced encodings are deferred until warranted by EDA.

## EDA and modeling safeguards

The implemented SQL joins item rows to product and seller attributes before aggregating to one row per order; it aggregates payments independently, then joins order-level aggregates. Verify join cardinality so source-record multiplication does not distort totals. Preserve nulls and missingness flags; do not silently convert missing product dimensions to zero. Use `seller_state` only where a unique seller state exists; otherwise retain diversity and same-state indicators. EDA may use the retrospective target to characterize patterns; model features must pass the stricter prediction-time availability test. Any supervised selection, encoding, or tuning must be learned on training data only, respecting the eventual temporal validation design.

**Next validation:** Confirm the actual Parquet schema and contents match the SQL, and check row count, unique `order_id`, label distribution, missingness and multi-seller behavior. Revisit estimated delivery date, freight, payment-method and catalog-timing assumptions before declaring features deployable. The SQL contains validation checks, but the attached SQL text alone does not demonstrate that those checks passed for this uploaded Parquet file.


## Implemented extraction: provenance and reproduction

**Source of truth:** `06_build_eda_orders.sql` defines the `eda_orders` temporary view in DuckDB. `07_validate_export_eda_orders.sql` repeats that view definition, adds diagnostic and export-gate checks, and executes `COPY ... TO 'data/processed/eda_orders.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)`. Run from the repository root with the original Olist CSVs under `data/raw/`. The view is temporary; the Parquet is a derived data artifact. Neither script modifies raw CSVs. Version-control both SQL scripts; do not rely on the Parquet alone as a reproducibility record.

**Scope of the extracted table:** One row per eligible order, *assuming the uniqueness of the input join keys*. The `orders` source is filtered to `order_status = 'delivered'`, non-null parsed actual delivery timestamp, and non-null parsed estimated delivery timestamp. The final query additionally uses inner joins to `customers` and order-level `item_agg`, so eligible orders lacking either relationship would be excluded; those exclusions must be assessed, not assumed zero. Only six of the nine Olist CSV files contribute to this table (`orders`, `customers`, `order_items`, `products`, `sellers`, `order_payments`). Review, geolocation, and category-translation data are not included. Source order dates are `TRY_CAST` to timestamps; price, freight and product dimensions/weight are `TRY_CAST` to doubles. Failed casts become null rather than raising errors, so validate casting outcomes.

**SQL semantics:** `COUNT(*)` counts item rows, not distinct products; `COUNT(DISTINCT ...)` ignores nulls. `SUM`/`MAX` ignore null values (and return null if all inputs are null), meaning sums of partially missing measurements are **observed-partial totals**, not confirmed full-order totals. `BOOL_AND`/`BOOL_OR` ignore null comparisons and may return null when all comparisons are unknown. The fields below are **constructed EDA variables**, not necessarily approved model inputs. All calculations are grouped by `order_id` unless stated otherwise.

## Actual EDA output-column dictionary (SQL-derived; 28 columns)

| Output column | Original source / precise construction | Purpose / important interpretation |
|---|---|---|
| `order_id` | `orders.order_id` (unchanged) | Join and audit identifier; not a default predictor. |
| `order_purchase_timestamp` | `TRY_CAST(orders.order_purchase_timestamp AS TIMESTAMP)` | Order chronology and prediction-time reference; timestamp cast. |
| `actual_delivery_date` | `CAST(TRY_CAST(orders.order_delivered_customer_date AS TIMESTAMP) AS DATE)` | Retrospective outcome construction only; **exclude from model inputs**. |
| `estimated_delivery_date` | `CAST(TRY_CAST(orders.order_estimated_delivery_date AS TIMESTAMP) AS DATE)` | Delivery promise date; whether available at purchase is unverified. |
| `late_delivery` | `CASE WHEN actual_delivery_date > estimated_delivery_date THEN 1 ELSE 0 END` | Target label: late by calendar date, not by elapsed hours; only eligible, non-null dates retained. |
| `purchase_month` | `EXTRACT(MONTH FROM purchased_at)` | Purchase seasonality, 1–12. |
| `purchase_weekday` | `EXTRACT(DOW FROM purchased_at)` | Weekday/workload, **0 = Sunday**, 6 = Saturday in DuckDB. |
| `purchase_hour` | `EXTRACT(HOUR FROM purchased_at)` | Purchase time, 0–23. No time-zone normalization implemented. |
| `promised_days` | `DATE_DIFF('day', CAST(purchased_at AS DATE), CAST(estimated_at AS DATE))` | Whole calendar-day gap between purchase date and estimated delivery date. |
| `customer_state` | `customers.customer_state` via `orders.customer_id` | Customer region; original column (join, not engineered). |
| `seller_state` | `single_seller_state` from item aggregate: if one distinct non-null `sellers.seller_state` and no item with missing seller state, then `MIN(seller_state)`, else null | Unambiguous seller state across all items; **not** restricted to exactly one seller, despite the original table's informal wording. |
| `distinct_seller_states` | `COUNT(DISTINCT sellers.seller_state)` | Number of non-null seller states across order items. |
| `all_sellers_same_state` | `BOOL_AND(sellers.seller_state = customers.customer_state)` across item rows | Whether all known item-seller states match customer state; can be null/partly unknown if source states are missing. |
| `item_count` | `COUNT(*)` over `order_items` rows | Item-row count; order complexity proxy. |
| `distinct_products` | `COUNT(DISTINCT order_items.product_id)` | Number of different product IDs. |
| `distinct_sellers` | `COUNT(DISTINCT order_items.seller_id)` | Number of different seller IDs. |
| `total_item_price` | `SUM(TRY_CAST(order_items.price AS DOUBLE))` | Sum of available listed item prices; null values are ignored. |
| `total_freight` | `SUM(TRY_CAST(order_items.freight_value AS DOUBLE))` | Sum of available freight values; timing of quote not verified. |
| `total_item_weight_g` | `SUM(TRY_CAST(products.product_weight_g AS DOUBLE))` after item–product join | Sum of available product weights across item rows (repeated product IDs counted once per item row); incomplete if weights missing. |
| `max_item_weight_g` | `MAX(TRY_CAST(products.product_weight_g AS DOUBLE))` | Maximum available item weight; null if all weights missing. |
| `total_item_volume_cm3` | `SUM(length_cm * height_cm * width_cm)` over item rows, using product table dimensions cast to doubles | Sum of available rectangular item-volume proxies, **not** measured shipping volume; incomplete if dimensions missing. |
| `missing_weight_items` | `COUNT(*) FILTER (WHERE products.weight_g IS NULL)` | Number of order item rows without a usable weight (including unmatched product joins/failed casts). |
| `missing_dimension_items` | `COUNT(*) FILTER (WHERE length_cm IS NULL OR height_cm IS NULL OR width_cm IS NULL)` | Number of item rows missing at least one usable dimension. |
| `single_product_category` | `MIN(product_category_name)` only when `COUNT(DISTINCT product_category_name) = 1` and no item category is null; otherwise null | Unambiguous category for **all items**, not automatically the first item/category. |
| `distinct_categories` | `COUNT(DISTINCT products.product_category_name)` | Number of non-null product categories. |
| `missing_category_items` | `COUNT(*) FILTER (WHERE products.product_category_name IS NULL)` | Number of item rows missing category; the earlier reference to `has_missing_category` was **incorrect**—no such field is created. |
| `missing_seller_state_items` | `COUNT(*) FILTER (WHERE sellers.seller_state IS NULL)` | Number of item rows with unknown seller state. |
| `has_boleto_payment` | `BOOL_OR(order_payments.payment_type = 'boleto')`, computed independently per `order_id` and left-joined | Indicator for any boleto method; **null** for no matching payment aggregate or wholly unknown comparisons, not automatically `FALSE`. Payment-method availability at purchase is unverified. |

## Construction decisions and unresolved methodological risks

**Why create these before EDA?** The recorded intention is to produce a manageable order-level analytical table for examining the candidate feature families and late-delivery outcome, while using SQL joins and aggregations suitable for a portfolio. These fields are already *implemented*, although individual predictive features remain provisional. This is an explanation of the implemented design, not evidence that every feature is justified for deployment.

**Potential incompleteness of numeric aggregates:** When one item lacks weight or dimensions, `total_item_weight_g` or `total_item_volume_cm3` can still be non-null because other items contribute. Analyze these totals together with their corresponding `missing_*_items` counts. Decide after EDA whether partially observed totals should be excluded, imputed, or explicitly flagged. No correction to the data has been made here.

**Join integrity:** `item_agg` left-joins each item to `products` and `sellers`, then aggregates. This is valid only if `product_id` and `seller_id` identify at most one row in the respective lookup datasets. Orders are then inner-joined to customers and item aggregates; source referential integrity and actual post-join cardinality require verification.

**Target conditioning / leakage:** The extracted table includes the target and target-related dates for retrospective EDA, which is legitimate. Neither actual delivery dates nor final delivered status may become predictors at order placement. Restricting to eventually delivered orders creates a selected population; do not interpret retrospective results as performance on all newly placed orders.

**Prediction-time availability:** Estimated delivery date, shipping quotes, item catalog characteristics, seller states, and payment method may look plausible at checkout, but their *historical* values or timestamps have not all been established. Final predictor eligibility remains pending evidence and assessment; EDA extraction does not certify availability.

**Document–SQL reconciliation:** The previous candidate table used `has_missing_category`, although the implemented name is `missing_category_items`; this has been corrected. `seller_state` can describe multiple sellers all in the same state, not only single-seller orders. No code or data changes are implied by these documentation corrections.

**Validation status:** Script `07_validate_export_eda_orders.sql` contains expected-count checks (`n_orders = 96,470`, `late_orders = 6,534`), uniqueness/validity checks, a diagnostic view and a gated export. These thresholds are assertions in the script, **not** independently verified measurements of the attached Parquet in this documentation audit. Inspect the Parquet schema and compare actual counts before claiming the exported artifact passed. Preserve failures and discrepancies if found.

## Initial modeling feature selection 

**Decision:** Retain 23 of the 28 columns in `eda_orders.parquet` as provisional predictors. Exclude `order_id`, `order_purchase_timestamp`, `actual_delivery_date`, `estimated_delivery_date`, and `late_delivery` from the predictor matrix. The identifier and purchase timestamp remain available for auditing and chronological splitting; `late_delivery` remains the target.

**Rationale:** Initial selection is based on prediction-time eligibility, domain knowledge, and leakage prevention, rather than selecting features solely from EDA correlations.

**Assumptions:** Delivery promises, seller assignments, freight charges, product catalog attributes, and payment information are assumed to represent values available at order placement. Historical availability has not been independently established. Payment method has particularly uncertain timing.

**Deferred:** Additional engineered features (`freight_share`, product density) and empirical feature selection. Compare feature configurations during model development, including sensitivity to `promised_days` and `has_boleto_payment`.

**Status:** Initial candidate set approved for modeling design; final feature selection and predictive usefulness remain subject to validation.