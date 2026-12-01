# Modeling specification — Olist late-delivery risk

> **Status update — 1 December 2026:** Historical modeling specification dated 16 November 2026. Implementation and model evaluation have since been completed. The initial 23-predictor configuration below is not the final model; see the [README](../README.md) for the final Version 1 configuration and results.

**Status:** Modeling-design decisions agreed on 2026-11-16; implementation and empirical feature selection pending.  
**Basis:** Project charter, `feature_selection.md`, SQL-derived 28-column order dataset, completed EDA, and targeted chronological split checks. This is a retrospective portfolio study, not a verified live-deployment specification.

## 1. Prediction problem and scope

**Research question:** Can late deliveries be predicted using information available at the time of order placement?

**Unit:** One order. **Prediction time:** `order_purchase_timestamp`, interpreted operationally as the completed-checkout/order-placement point. **Target:** `late_delivery = 1` if the actual customer delivery **calendar date** is after the estimated delivery **calendar date**; otherwise 0. **Eligible historical population:** orders marked delivered with both dates available. The analytical dataset has 96,470 orders, of which 6,534 (6.77%) are late.

Evaluation estimates risk **conditional on eventual delivery**, P(Late | Delivered, X), rather than late-delivery risk for every newly placed order. Canceled, undelivered, and unlabelable orders are outside the evaluated population. Operational feature availability at checkout is not independently timestamp-verified.

## 2. Initial feature set and eligibility

Of 28 SQL-exported columns, **23 are provisional candidate predictors**. The five excluded from the predictor matrix are `order_id` (audit ID), `order_purchase_timestamp` (split and derived calendar features), `actual_delivery_date` (post-purchase outcome), `estimated_delivery_date` (raw date; represented by `promised_days`), and `late_delivery` (target). Exclusion from predictors does not mean deletion from the analytical dataset.

The 23 candidates are:

- **Purchase calendar (3):** `purchase_month`, `purchase_weekday`, `purchase_hour`.
- **Delivery promise (1):** `promised_days`.
- **Geography (4):** `customer_state`, `seller_state`, `distinct_seller_states`, `all_sellers_same_state`.
- **Order composition (3):** `item_count`, `distinct_products`, `distinct_sellers`.
- **Costs (2):** `total_item_price`, `total_freight`.
- **Product logistics (3):** `total_item_weight_g`, `max_item_weight_g`, `total_item_volume_cm3`.
- **Category (2):** `single_product_category`, `distinct_categories`.
- **Missing-item counts (4):** `missing_weight_items`, `missing_dimension_items`, `missing_category_items`, `missing_seller_state_items`.
- **Payment (1):** `has_boleto_payment`.

These are **eligibility candidates**, not empirically confirmed useful predictors. The purchase calendar is derived from the prediction timestamp. We provisionally assume the delivery promise, order contents, seller assignment, shipping quote, product catalog information, and payment selection correspond to checkout-time information; the historical dataset does not prove point-in-time availability. Seller routing and static catalog snapshots are particularly uncertain; payment method has no observation timestamp. `promised_days` is legitimate if the promise was established by checkout, despite its relationship to the target threshold. Plan sensitivity comparisons without `promised_days` and without `has_boleto_payment` during modeling if feasible.

**Deferred engineering:** `freight_share` and product density, explored in EDA, are not in the initial 23-feature set. Consider them only after baseline evaluation and with explicit denominator/zero handling. Do not discard predictors solely for weak univariate associations or pairwise correlations.

Detailed SQL definitions, source provenance, and limitations remain in `feature_selection.md` and the SQL construction script.

## 3. Initial preprocessing rules

These are **planned transformations**, not operations already executed. Learned preprocessing parameters must be fitted using training data only.

**Missing numerical values:** Use training-set median imputation for `total_item_weight_g`, `max_item_weight_g`, and `total_item_volume_cm3`. Retain existing missing-item counts. Do not interpret missing measurements as zero.

**Structural categorical nulls:** For `seller_state`, distinguish `MULTIPLE_STATES` (more than one known seller state) from `UNKNOWN_STATE` (genuinely missing seller-state information, including defensive handling of future missing data). For `single_product_category`, distinguish `MULTIPLE_CATEGORIES` (multiple known categories, no missing category) from `UNKNOWN_CATEGORY` (missing category information, including mixed known/unknown cases). Existing count predictors preserve more detail. Verify precedence in implementation against the SQL semantics.

**Nullable Booleans:** Encode `all_sellers_same_state` and `has_boleto_payment` with `TRUE`, `FALSE`, and `UNKNOWN` states; do not silently map null to false.

**Categorical encoding:** One-hot encode customer/seller states, single product category, and the nullable Booleans, with `drop=None` and `handle_unknown='ignore'`. One-hot encode `purchase_month`, `purchase_weekday`, and `purchase_hour` for the initial model. Rare-category grouping is optional if evidence warrants it. Avoid target encoding initially.

**Other numerical features:** Retain their measured values and count representations. Use `StandardScaler` for numerical inputs in the regularized logistic-regression pipeline; scaling is generally unnecessary for tree-based models. Any constant-feature filter should be trained on training data; it is optional and should be placed appropriately within the pipeline.

**Unusual values:** Retain the observed six zero-weight orders, 336 zero-freight orders, and other extreme values initially. No automatic row removal, winsorization, or log transformation. Observed zero and missing are different states. Review transformations only if model diagnostics justify them.

## 4. Chronological validation design

Partition **by purchase timestamp**, not delivery date:

| Partition | Purchase period | Orders | Late orders | Late rate |
|---|---|---:|---:|---:|
| Training | 2017-01-01 to 2018-03-31 | 64,053 | 5,110 | 7.98% |
| Embargo | 2018-04-01 to 2018-04-30 | Excluded | — | — |
| Validation | 2018-05-01 to 2018-06-30 | 12,845 | 514 | 4.00% |
| Test | 2018-07-01 to 2018-08-31 | 12,507 | 601 | 4.81% |

Use half-open timestamp bounds in code (`>=` first day, `<` first day of following period). Exclude the 267 orders from 2016 from this split design. Other orders outside the specified windows are likewise not assigned to these partitions. Keep complete purchase cohorts; **do not filter individual rows by `actual_delivery_date`**. The test set is reserved for final evaluation, not tuning or feature selection.

**Label-maturity qualification:** At a hypothetical May 1, 2018 training cutoff, 226 of the 64,053 training orders (0.35%) had not yet been delivered. The April embargo substantially reduces but does not eliminate outcome overlap. Including all 64,053 orders is therefore a **retrospective evaluation with matured historical labels**, **not** a strictly executable May 1 deployment simulation. A stricter production backtest would need a separate, explicitly designed label-availability policy. Do not claim the embargo eliminates all leakage risk. The validation and test cohorts are evaluated retrospectively after outcomes mature.

Temporal prevalence differs materially across periods; interpret AP, calibration, and other metrics alongside each partition's observed late-delivery rate.

## 5. Baselines and evaluation

**Planned models:** (1) constant-probability baseline using training prevalence; (2) simple `promised_days`-only ranking heuristic, with direction established using training data; (3) regularized logistic regression; (4) `HistGradientBoostingClassifier`. The heuristic is evaluated on ranking metrics unless explicitly converted into a probability model. More complex models must demonstrate value over simpler approaches.

**Primary metrics:** Average Precision (AP; ranking/discrimination), Brier Score (probability error), and Precision@10% / Recall@10% (operational prioritization). Top 10% means the highest predicted risk scores within each evaluated cohort, reflecting a **hypothetical** review capacity, not an established Olist constraint.

**Secondary metrics:** ROC-AUC, Log-Loss, calibration plots, Lift@10% (Precision@10% divided by cohort prevalence), and conventional precision, recall, and F1 at a threshold chosen using validation data. Report observed prevalence alongside performance. Accuracy alone is inappropriate as a principal measure given class imbalance.

Use validation data for model comparison, threshold decisions, and tuning; keep final test outcomes untouched until the selected approach is fixed. AP is the primary ranking comparison criterion, but final interpretation must also address probability reliability and operational usefulness. ROC-AUC is less directly affected by prevalence shifts than AP, but not guaranteed constant under distribution change.

## 6. Implementation boundary and open limitations

**Agreed now:** Problem, conditional population, initial 23 candidates, provisional preprocessing, retrospective temporal partitions, planned baselines, and evaluation criteria.

**Not yet done:** Construct split-specific model matrices/pipelines; fit imputation/encoders/scalers; train or tune models; assess feature importance or feature-group ablations; evaluate calibration, uncertainty, or test performance. No model-performance results are claimed.

**Carry forward:** Historical checkout availability is assumed rather than verified; delivered-only population limits generalization; the retrospective training cohort includes 226 labels not known on May 1; temporal prevalence shifts may impair calibration; observed EDA associations are not causal effects. Additional feature engineering and model refinements require validation evidence.

**Next phase:** Modeling Implementation and Baseline Evaluation. Implement this specification incrementally, verify row/target counts and split boundaries, fit preprocessing only on training data, then evaluate initial baselines on validation data before touching the final test set.
