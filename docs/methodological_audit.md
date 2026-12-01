# Retrospective Methodological Audit

> **Status update — 1 December 2026:** Historical development-stage audit dated 25 November 2026, not the final pre-publication audit. Its findings reflect the evidence available at that stage. Subsequent verification and final limitations are recorded in the [progress log](project_progress.md) and [README](../README.md).

**Date:** 2026-11-25  
**Phase:** Model implementation and evaluation

## 1. Objective

Assess the methodological validity of the existing baseline and predictive modeling experiments before proceeding to feature importance, ablation experiments and feature engineering.

## 2. Methodological and implementation findings

| Audit area | Finding | Decision |
|---|---|---|
| Predictor eligibility | Historical availability cannot be independently verified for all predictors. | Retain predictors provisionally and perform planned sensitivity analyses. |
| Target leakage | No direct computational target leakage identified in the reviewed SQL and modeling code. | No correction required. |
| Exploratory data analysis | Initial EDA included observations subsequently assigned to validation and test partitions. | Disclose prior exposure and prevent further test-period exploration until final evaluation. |
| Target population | Analysis is restricted to eventually delivered orders. | Retain scope and acknowledge limited generalizability to all incoming orders. |
| Temporal partitioning | Chronological boundaries and partition integrity checks are correctly implemented. | Retain existing partitions. |
| Label maturity | 226 training orders (0.35%) had not been delivered by the hypothetical May 1, 2018 training cutoff. | Retain the retrospective matured-label design and disclose its departure from realistic historical deployment. |
| Preprocessing | Imputation, scaling and categorical encoding are fitted exclusively on training data during model fitting. | No correction required. |
| Evaluation metrics | Ranking, probability and operational metrics are correctly implemented. | Retain existing evaluation functions. |
| Baselines | Constant probabilities are derived from training prevalence. The promised-days heuristic uses a fixed ranking rule. | Retain both baselines. |
| Score ties | Operational metrics resolve tied scores using original observation order. | Revisit during operational evaluation. |
| Test isolation | No test-set fitting, prediction or performance calculation identified in the reviewed modeling scripts. | Preserve test isolation during subsequent model development. |

## 3. Preliminary feature diagnostics

Reproducible code and outputs for these preliminary diagnostics are preserved in notebooks/02_feature_analysis.ipynb

### 3.1. Predictor variability

Training data contained one constant predictor (`missing_seller_state_items`) and several near-constant predictors.

The dominant value accounted for 99.98% of observations in both `missing_weight_items` and `missing_dimension_items`.

Low variability alone does not establish that a predictor lacks predictive value.

### 3.2. Predictor redundancy

The following numerical predictor pairs exhibited high absolute Spearman correlations in training data:

| Predictor pair | Spearman correlation |
|---|---:|
| Missing weight items / missing dimension items | 1.000 |
| Total item weight / maximum item weight | 0.983 |
| Distinct categories / missing category items | -0.841 |

These findings will inform subsequent feature analysis and ablation experiments. No predictors were removed during the audit.

### 3.3. Temporal distribution differences

The largest observed numerical distribution differences between training and validation were:

| Predictor | Training median | Validation median | KS statistic |
|---|---:|---:|---:|
| Total freight | 16.74 | 18.30 | 0.1622 |
| Promised days | 24.00 | 25.00 | 0.0913 |
| Total item volume | 7752 | 6300 | 0.0477 |
| Total item price | 85.00 | 89.99 | 0.0360 |
| Total item weight | 800 | 700 | 0.0310 |

Late-delivery prevalence decreased from 7.98% in training to 4.00% in validation.

These results establish temporal differences between the populations but do not establish the causes of model performance deterioration.

The preliminary feature diagnostics were restricted to training and validation data. Further feature investigation is deferred to the planned feature analysis stage.

## 4. Audit limitations

The implementation review was primarily based on source-code inspection and previously recorded results. It did not constitute a complete independent execution or automated testing of the modeling pipeline.

The influence of incomplete label maturity and prior full-dataset exploratory exposure on final performance estimates has not been quantified.

The final test partition is held out from model fitting and tuning, but not from initial exploratory analysis.

## 5. Conclusion

No critical implementation defects requiring immediate correction were identified within the scope of this audit.

The existing experimental design is retained for the retrospective portfolio study, subject to the methodological limitations documented above.

No models were retrained, predictors removed or partition boundaries modified during the audit.

Subsequent work will proceed with feature importance analysis, targeted ablation experiments and feature engineering. The identified methodological limitations must also be reflected in the final project report.