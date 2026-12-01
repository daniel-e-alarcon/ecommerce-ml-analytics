# Project development record

This document summarizes the completed development milestones, methodological decisions and verification evidence. Detailed experiments and numerical results are retained in the analytical notebooks and `reports/`; the [README](../README.md) summarizes the final findings.

## 1. Data feasibility and validation

Validated all nine Olist source tables using `validate_data.py` and SQL scripts 01–05. Checks covered schema, missingness, duplicates, candidate keys, relational integrity, temporal consistency and target feasibility.

- All six core transactional relationships passed referential-integrity checks. Supplementary geographic and category lookups had incomplete coverage; geolocation ZIP prefixes and review IDs were nonunique.
- Eight orders marked delivered lacked actual delivery timestamps; 23 orders had delivery timestamps preceding carrier handoff. Post-purchase shipping events were excluded from predictors.
- Of 99,441 source orders, 96,470 met the delivered-order eligibility criteria; 6,534 were late (6.77%).

**Decision:** Proceed with order-level late-delivery prediction, defining lateness by actual versus estimated delivery calendar dates. Preserve raw data and qualify the delivered-only population and historical checkout-time feature availability.

Evidence: `reports/data_quality.json`, `reports/raw_manifest.json`, `sql/01_data_validation.sql` through `sql/05_predictor_feasibility.sql`.

## 2. Analytical dataset and exploratory analysis

Constructed a 28-column order-level dataset using SQL joins and separate item and payment aggregations. Verified one row per eligible order, with no loss of eligible orders. SQL 06 records the initial construction; SQL 07 is the canonical validated export.

Exploratory analysis identified potentially informative associations involving delivery promises, geography, freight and product categories. Relationships varied across time and subgroups; these findings are descriptive rather than causal.

**Decision:** Begin modeling with 23 candidate predictors, based on domain rationale and assumed prediction-time eligibility rather than univariate associations alone.

Evidence: [feature design](feature_selection.md), `sql/07_validate_export_eda_orders.sql`, `notebooks/01_exploratory_data_analysis.ipynb`.

## 3. Modeling design and preprocessing

Adopted chronological purchase-date partitions rather than random splitting:

| Partition | Purchase period | Orders | Late rate |
|---|---|---:|---:|
| Training | Jan 2017–Mar 2018 | 64,053 | 7.98% |
| Embargo | Apr 2018 | Excluded | — |
| Validation | May–Jun 2018 | 12,845 | 4.00% |
| Test | Jul–Aug 2018 | 12,507 | 4.81% |

Implemented partition integrity checks in `split_data.py` and reusable training-only preprocessing in `preprocess_data.py`. The initial pipeline produced 186 transformed features and passed dimension and finite-value checks.

**Decision:** Use Average Precision (AP), probability-quality metrics and hypothetical fixed-capacity ranking metrics. Retain complete purchase cohorts while acknowledging that 226 training orders had unresolved outcomes at the hypothetical May 1 cutoff. Initial full-dataset EDA also limits test independence; no subsequent test-driven fitting or selection was performed.

Evidence: [initial modeling specification](modeling_specification.md), [methodological audit](methodological_audit.md), `split_data.py`, `preprocess_data.py`.

## 4. Baselines and model comparison

Implemented a constant-probability baseline using training prevalence and a heuristic ranking orders by ascending promised delivery duration. Compared logistic regression, histogram gradient boosting, random forest and XGBoost using bounded hyperparameter searches and the same chronological development partitions.

| Model | Initial validation AP | Optimized validation AP (23 predictors) |
|---|---:|---:|
| Logistic regression | 0.1193 | 0.1207 |
| Histogram gradient boosting | 0.0573 | 0.0899 |
| Random forest | 0.0623 | 0.0709 |
| XGBoost | 0.0668 | 0.1074 |

Restricting tree complexity improved validation performance and reduced generalization gaps. Logistic regression remained the leading candidate; XGBoost was the strongest alternative. The heuristic's discrimination varied substantially between training and validation.

Evidence: training scripts, `reports/model_training_metrics.csv`, `reports/model_validation_metrics.csv`, `reports/optimized_model_comparison.csv`, `notebooks/03_additional_model_comparison.ipynb`.

## 5. Feature refinement and calibration

Coefficient and permutation-importance analyses identified delivery promises and geography as important predictors. Five targeted ablations and a combined-removal experiment supported excluding four missingness indicators and maximum item weight as direct predictors. Evaluated freight share, product density and freight per item; retained freight share for logistic regression only.

**Decision:** Retain 19 predictors in the final logistic regression, including freight share, and retain `C=10` following refinement. Two missingness indicators remain necessary auxiliary inputs for categorical preprocessing.

Sigmoid and isotonic calibration fitted on May and evaluated on June worsened Brier score and log loss for all three leading configurations. June contained only 71 positive observations and prevalence differed substantially between the two months. Removing purchase month also worsened June probability accuracy.

**Decision:** Retain uncalibrated probabilities and purchase month. Do not tune further on the test partition.

Evidence: `notebooks/02_feature_analysis.ipynb`, `notebooks/04_probability_calibration.ipynb` and associated reports.

## 6. Operational evaluation and reliability

Compared probability thresholds and intervention capacities of 1%, 5%, 10%, 20% and 30%. The default 0.50 threshold produced no positive classifications for the three retained candidates. Logistic regression performed best at 5%–30% validation capacity; XGBoost performed best at 1%.

Subgroup and temporal analysis identified substantial geographic recall disparities and changing prevalence and probability reliability. Weekly capacity allocation reduced validation recall relative to global ranking. The Brazilian truck drivers' strike was considered as potential historical context, not an established causal explanation.

Conducted 2,000 individual-order and 2,000 weekly block bootstrap iterations. Weekly resampling widened intervals; logistic regression's validation operational advantage over the other fitted models remained supported by exploratory paired comparisons. These comparisons do not account for prior model selection.

**Decision:** Select uncalibrated logistic regression with L2 regularization, `C=10`, `max_iter=1000` and 19 predictors before final test evaluation. Capacity-based results describe retrospective cohort ranking, not a live intervention policy.

Evidence: `notebooks/05_operational_evaluation.ipynb` through `notebooks/07_statistical_uncertainty.ipynb` and associated reports.

## 7. Final pipeline and held-out evaluation

Centralized final preprocessing and model construction in reusable Python functions while retaining historical configurations. Verified identical transformed matrices, feature ordering and validation probabilities against the earlier implementation. All seven historical validation metrics matched within absolute tolerance `1e-12`.

Final test performance deteriorated relative to validation: AP declined from 0.1218 to 0.0802 and ROC-AUC from 0.7630 to 0.6332. At 10% capacity, logistic regression identified 98 late orders, compared with 211 using the promised-days heuristic. The heuristic outperformed the selected model at every evaluated capacity.

Subgroup and temporal weaknesses persisted. Weekly block bootstrap intervals were wider than individual-order intervals across all six evaluated test metrics. The ten weekly cohorts provide limited evidence about temporal generalization; intervals are conditional on the fitted model. Heuristic comparisons are descriptive rather than paired significance assessments.

**Decision:** Do not recommend operational deployment of the selected model. Preserve the negative results without test-driven model reselection or optimization. No intervention effectiveness or financial benefit was established.

Evidence: `notebooks/verify_final_pipeline.ipynb`, `notebooks/08_final_model_evaluation.ipynb`, `reports/test_model_metrics.csv` and associated test reports.

## 8. Engineering and pre-publication verification

Implemented `save_final_model.py` for training-only reconstruction and serialization of the complete pipeline. Added five automated tests covering freight-share calculation, preprocessing edge cases, independent model instances, evaluation metrics and serialization. Consolidated shared evaluation logic and improved import safety and report-path handling.

Reviewed two pre-publication audits; neither identified a confirmed critical defect. Follow-up checks established that the processed dataset contained no partially observed weight or volume orders and no orders with missing seller-state information. Six zero-weight and 336 zero-freight orders were retained.

At 10% test capacity, 297 of 306 orders tied at seven promised days were selected. Alternative tie-breaking can change the heuristic's detected late-order count by at most nine, insufficient to reverse its observed advantage over logistic regression at this capacity. Exact top-k metrics remain sensitive to regenerated dataset ordering; historical results were retained.

### Reproducibility checks — 1 December 2026

| Check | Result |
|---|---|
| Fresh Windows Python 3.12.10 environment | Created successfully |
| All 12 pinned direct dependencies | Installed successfully |
| `pip check` | No broken requirements |
| `python -m pytest tests -v` | 5 passed (8.12 s) |
| Partition integrity | Passed; historical counts reproduced |
| Final model reconstruction and serialization | Passed |
| Reload prediction equivalence | Passed across 12,845 validation orders |
| Reconstructed validation AP | 0.12184388072956653 |
| Reconstructed test AP | 0.08020747781761928 |

SQL dataset regeneration was verified in the original environment; the original analytical dataset was restored to preserve row ordering. The fresh-environment checks used that existing dataset. Full raw-data-to-report reproduction in a fresh environment was not performed.

Historical provenance fingerprints (SHA-256):

- Processed dataset: `D4BD9590AD7F994321F73A820430B735D75FB3E8B0C6719E620A96308395B707`
- Ordered training identifiers: `2c45462ca3efcd1b0119265914fee8f4209424da59c4492ec6c07e121a0df7b4`
- Ordered validation identifiers: `a9d882c53c4cebf1620652979c3b8cedbd664c4ae9e031c8fbd88e0c896c22b9`

These fingerprints establish a historical comparison baseline, not proof of identical regenerated row ordering.

## 9. Final scope and publication status

The project concludes as a retrospective applied data science study with a reusable model pipeline and automated tests. Deployment, hosting, monitoring and Version 2 are not being pursued. Obsolete release plans were removed from the pending public tree, and historical design documents were labeled accordingly.

The processed Parquet was removed from Git tracking without deleting the local file; its exclusion by `.gitignore` was verified. Historical commit `b7986d4` retains the derived dataset. History was not rewritten; applicable data attribution and licence conditions are documented in the README. No raw datasets or fitted model artifacts appeared in the tracked-file listing. Git diff checks found no whitespace errors before the final documentation amendments.

**Status:** Analytical development and scoped local verification complete. Final commit and public GitHub publication remain pending.
