### Data quality validation 

Automated validation completed across all nine Olist CSV files using `validate_data.py`. Results saved in `reports/data_quality.json`.

Checks included inferred data types, row counts, missingness, exact duplicate rows, candidate-key uniqueness and nulls, and selected numeric validity constraints.

**Findings:** The geolocation table contains 261,831 duplicate-row occurrences. The reviews table has 814 repeated `review_id` occurrences beyond the number of distinct IDs, so `review_id` is not unique. Other candidate keys passed. No violations were found in the implemented numeric checks.

Missing delivery timestamps and product attributes require consideration during target and predictor feasibility assessment.

**Outstanding:** Investigate duplicate implications for joins, validate relational and temporal consistency, and assess prediction feasibility. No records have been modified or excluded.

### Relational integrity 

Validated nine direct relationships across the Olist tables using `sql/02_relational_integrity.sql`.

All six core transactional relationships had zero unmatched records. Supplementary lookup relationships had unmatched records: customers–geolocation (278), sellers–geolocation (7), and products–category translations (623).

Order items, payments, and reviews exhibit one-to-many relationships with orders. The reviews table contains 789 repeated review IDs, accounting for 814 additional occurrences. Geolocation ZIP prefixes are nonunique, so direct joins require care to prevent row multiplication.

**Conclusion:** No critical relational-integrity problems were identified for the proposed analysis. Lookup coverage and join cardinality must be considered when constructing the analytical dataset. No source records were modified.

### Temporal integrity 

Validated order timestamp coverage, missing delivery dates by status, and chronological consistency using `sql/03_temporal_integrity.sql`.

The dataset contains 99,441 orders, with purchase dates spanning September 2016 to October 2018. Of these, 2,965 lack actual delivery timestamps, including 8 orders marked as delivered. Another 23 records have customer delivery timestamps preceding carrier handoff timestamps.

No violations were detected in the other chronological checks reported.

**Conclusion:** No widespread temporal inconsistencies were identified. The 8 delivered orders without delivery timestamps cannot receive a late-delivery label from the available dates. The 23 carrier/delivery anomalies require consideration if shipping-event timing is used. Raw data remain unchanged.

### Target feasibility 

Evaluated a provisional late-delivery target using `sql/04_target_feasibility.sql`. An order was classified as late when its actual delivery calendar date exceeded its estimated delivery calendar date.

Of 99,441 orders, 96,470 met the provisional eligibility criteria (delivered status and both delivery dates present). Among eligible orders, 6,534 (6.77%) were late and 89,936 (93.23%) were on time.

**Conclusion:** The dataset contains sufficient positive examples for conventional binary classification and meaningful evaluation. Class imbalance requires appropriate metrics and baselines; accuracy alone is unsuitable.

**Unresolved:** Restricting analysis to delivered orders creates a selected population. The final target population, prediction time, and availability of checkout-time predictors must be established before modeling.

### Predictor feasibility

Evaluated candidate predictor completeness and order-level join integrity using `sql/05_predictor_feasibility.sql`.

All 96,470 eligible orders were retained, with one row per order. Customer location, item prices, freight charges, and order-item information were complete. Product categories were missing for at least one item in 1,392 orders (1.44%); product weights were missing in 16 orders (0.02%). Orders contained between 1 and 21 items.

**Conclusion:** The available data support constructing an order-level feature dataset with limited missingness. However, the SQL check establishes completeness, not historical availability at prediction time. Post-purchase variables must be excluded, and checkout-time availability of the estimated delivery date and other candidate predictors remains an assumption to justify.

### Final data feasibility assessment 

**Decision:** Proceed to project specification and modeling design using the Olist Brazilian E-Commerce dataset.

Initial validation across nine CSV tables found no critical structural, relational, or temporal problems preventing further analysis. The provisional late-delivery outcome contains 6,534 positive cases among 96,470 eligible delivered orders (6.77%). Candidate customer, order, and product information can be assembled at order level with limited missingness.

**Known limitations:** The provisional target excludes orders not recorded as delivered; this creates a selected population. The dataset is historical and specific to Brazilian e-commerce. Some supplementary lookup records are unmatched, review IDs are not unique, and geolocation ZIP prefixes are repeated. Minor timestamp inconsistencies were identified.

**Outstanding methodological decisions:** Define the business use case, prediction time, eligible population, final outcome definition, permitted predictors, validation strategy, and evaluation criteria. Verify that proposed predictors were available at the intended prediction time.

**Conclusion:** Data feasibility is sufficient to continue. Predictive usefulness and operational applicability have not yet been established. No raw data have been modified.

### Initial EDA feature selection and dataset construction 

Selected nine candidate feature families using domain knowledge and documented their rationale, sources, exclusions, and availability assumptions in `docs/feature_selection.md`.

Created `sql/06_build_eda_orders.sql` to construct an order-level EDA view in DuckDB.

**Initial validation results:**
- Total orders: 96,470
- Distinct orders: 96,470
- Late deliveries: 6,534 (6.77%)
- Orders missing payment indicator: 1
- Orders without a uniquely defined seller state: 509

The primary structural checks match previous feasibility results. The two additional findings require consideration during EDA. The view has not yet undergone detailed feature-level validation.

**Next:** Inspect the generated columns and begin exploratory data analysis.

### Exploratory data analysis completed 

Completed `01_exploratory_data_analysis.ipynb`, examining late-delivery prevalence, temporal patterns, delivery promises, geography, payments, order complexity, freight costs, product characteristics, and feature correlations.

The analysis covered 96,470 delivered orders, including 6,534 late deliveries (6.77%). Geographic relationships, delivery promises, freight costs, and product categories showed potentially informative associations with late delivery. Several relationships varied across subgroups or years, and all findings remain descriptive.

Corrected a notebook dependency and successfully executed all cells after restarting the kernel. The EDA conclusions and methodological limitations are documented in the notebook. Raw data remain unchanged.

**Next:** Finalize the modeling specification, including the prediction population, prediction timestamp, eligible predictors, temporal validation strategy, baselines, and evaluation metrics.

### Modeling specification and feature design completed 

Completed the six-step modeling-design phase and consolidated the approved decisions in `docs/modeling_specification.md`, referencing `docs/feature_selection.md` for SQL-derived definitions. Defined order-placement prediction of late delivery among historically delivered orders, 23 provisional candidate predictors from 28 exported columns, initial missingness and encoding rules, and four planned baseline/model approaches with discrimination, probability-quality, and operational metrics.

**Chronological evaluation design:** Training purchases Jan 2017–Mar 2018 (64,053 orders; 5,110 late), April 2018 embargo, validation May–Jun 2018 (12,845; 514 late), and test Jul–Aug 2018 (12,507; 601 late). Complete purchase cohorts are retained without row-level filtering by delivery date. At May 1, 226 training orders had outcomes not yet observed; this is a retrospective matured-label evaluation, not a strictly faithful May 1 training simulation.

**Outstanding limitations:** Checkout-time feature availability is not historically verified, the study conditions on eventual delivery, and temporal late-delivery prevalence shifts. The final predictor set remains subject to empirical validation. No model has yet been trained.

**Next:** Modeling Implementation and Baseline Evaluation: implement chronological partitions and training-only preprocessing, fit simple baselines, and inspect validation performance before final test evaluation.

### Chronological data partitioning 

Implemented `split_data.py` with reusable functions for chronological partitioning and integrity verification.

**Verified results:** Training: 64,053 orders (7.98% late); validation: 12,845 (4.00%); test: 12,507 (4.81%). April 2018 excluded as the embargo period.

All automated checks passed for partition sizes, date boundaries, target completeness, order-ID uniqueness, and absence of overlap. Missing values were inspected separately for each partition and were consistent with the previously specified preprocessing strategy.

**Methodological limitation:** The partitions retain the previously documented retrospective matured-label design; the April embargo does not fully eliminate outcome-availability leakage at the historical training cutoff.

**Next:** Implement training-only preprocessing, including missing-value treatment, categorical encoding, and numerical scaling.

### Model preprocessing implemented and verified 

Implemented `preprocess_data.py` with a reusable scikit-learn preprocessing pipeline for 23 predictors (15 numerical, 8 categorical).

The pipeline handles structural missingness in seller states and product categories, converts nullable Boolean predictors into explicit categories, imputes three numerical features using training-set medians, standardizes numerical predictors, and applies one-hot encoding to categorical predictors.

The implementation combines custom `FunctionTransformer` steps, `Pipeline`, and nested `ColumnTransformer` components. Preprocessing parameters are fitted on training data only and subsequently applied to validation data.

**Verified results:** Training matrix: 64,053 × 186; validation matrix: 12,845 × 186. Both have consistent feature dimensions and passed finite-value checks.

**Limitations:** Verification establishes successful execution and basic output integrity, not exhaustive correctness under unusual inputs. The test partition remains untouched.

**Next:** Implement simple prediction baselines and evaluate them on validation data.

### Simple baseline evaluation completed

Implemented `evaluate_baselines.py` to evaluate two simple benchmarks on the chronological validation partition (12,845 orders; 4.00% late deliveries).

**Constant-probability baseline:** Assigned every validation order the training late-delivery rate (7.98%). Results: PR-AUC = 0.0400, ROC-AUC = 0.5000, Brier score = 0.0400.

**Promised-days heuristic:** Ranked orders by the negative of `promised_days`, assuming shorter delivery promises indicate greater lateness risk. Results: PR-AUC = 0.0567, ROC-AUC = 0.6494. Brier score was not calculated because heuristic scores are not probabilities.

**Interpretation:** The promised-days heuristic provides modest discrimination beyond the constant baseline. This does not establish a causal relationship between delivery promises and lateness.

Both baselines were evaluated on validation data only. The test partition remains untouched.

**Next:** Train logistic regression using the established preprocessing pipeline and compare its validation performance against these benchmarks.

### Model implementation and initial performance comparison 

Implemented `train_logistic_regression.py` and `train_gradient_boosting.py` using the established preprocessing pipeline. Created `model_evaluation.py` to centralize evaluation metrics and results persistence. Updated the baseline and model training scripts to use the shared evaluation functions.

**Verified validation results:** Logistic regression achieved Average Precision = 0.1193, ROC-AUC = 0.7652, Brier score = 0.0372, and log-loss = 0.1537. Gradient boosting achieved Average Precision = 0.0573, ROC-AUC = 0.6466, Brier score = 0.0388, and log-loss = 0.1667.

**Operational performance:** Logistic regression achieved Precision@10% = 13.70%, Recall@10% = 34.24%, and Lift@10% = 3.42. Gradient boosting achieved 5.21%, 13.04%, and 1.30, respectively.

**Generalization assessment:** Evaluated both fitted models on the training partition. Logistic regression achieved training ROC-AUC = 0.7622, compared with validation ROC-AUC = 0.7652. Gradient boosting achieved training ROC-AUC = 0.8653, compared with validation ROC-AUC = 0.6466. The substantial generalization gap for gradient boosting is consistent with overfitting, temporal distribution shifts, or both.

Results are stored separately in `reports/model_validation_metrics.csv` and `reports/model_training_metrics.csv`. Verified that repeated execution updates existing validation results without duplicating entries.

**Methodological notes:** The promised-days heuristic achieved a training ROC-AUC of 0.5110, weakly supporting the chosen ranking direction. Its higher validation ROC-AUC of 0.6494 suggests possible temporal variation. Tied scores retain their original observation order during top-10% selection. Differences in target prevalence between training (7.98%) and validation (4.00%) complicate direct comparisons of prevalence-sensitive metrics.

**Conclusion:** Logistic regression outperformed both baselines and gradient boosting across all comparable validation metrics. It also demonstrated substantially more stable discrimination across the training and validation periods. Neither model has undergone hyperparameter optimization. The test partition remains unevaluated.

**Next:** Investigate whether stronger regularization improves gradient boosting's temporal generalization, followed by systematic model optimization and comparison.

### Hyperparameter evaluation completed 

Conducted bounded hyperparameter searches for logistic regression and histogram-based gradient boosting using the established chronological training and validation partitions, preprocessing pipeline, and evaluation metrics.

**Gradient boosting:** Evaluated 12 configurations combining `max_leaf_nodes` = [3, 7, 15, 31] and `min_samples_leaf` = [20, 100, 200], with `random_state=42` and `early_stopping=False`. The best configuration according to validation Average Precision used 7 maximum leaf nodes and 200 minimum samples per leaf.

This configuration achieved validation Average Precision = 0.0899, ROC-AUC = 0.7298, Brier score = 0.0377, and log-loss = 0.1581. Operational performance was Precision@10% = 9.88%, Recall@10% = 24.71%, and Lift@10% = 2.47.

Restricting tree complexity substantially improved validation performance relative to the default configuration. The training–validation ROC-AUC gap decreased from 0.2187 to 0.0517. These findings are consistent with reduced overfitting, although temporal distribution shifts may also contribute to the observed generalization gap.

**Logistic regression:** Evaluated six inverse regularization strengths (`C` = [0.001, 0.01, 0.1, 1, 10, 100]) using L2 regularization and `max_iter=1000`. The respective iteration counts were 16, 38, 84, 63, 74, and 85. All configurations completed below the iteration limit without reported convergence warnings.

The best configuration according to validation Average Precision was `C=10`, achieving Average Precision = 0.1207, ROC-AUC = 0.7634, Brier score = 0.0372, and log-loss = 0.1535. Operational performance was Precision@10% = 14.01%, Recall@10% = 35.02%, and Lift@10% = 3.50.

Strong regularization reduced both training and validation discrimination, consistent with underfitting. Performance largely plateaued at weaker regularization strengths. The improvement over the default configuration (`C=1`) was marginal, and its statistical reliability has not been established.

**Implementation and verification:** Added a shared `print_metrics()` function to `model_evaluation.py` to provide concise, consistently formatted console summaries. Both training scripts were successfully rerun. Verified 20 unique validation entries and 18 unique training entries in the existing CSV reports, including all 18 fitted model configurations. Complete evaluation metrics remain stored at full numerical precision.

**Conclusion:** Logistic regression remains the strongest model family under the current experimental conditions. Retain `C=10` as the provisional leading logistic regression configuration and `max_leaf_nodes=7`, `min_samples_leaf=200` as the leading gradient boosting configuration, based on validation Average Precision. No further hyperparameter search is planned at this stage. The test partition remains unevaluated.

**Next:** Conduct the retrospective methodological audit before proceeding with feature importance analysis, targeted feature ablations, and feature engineering.

## Retrospective methodological audit

Reviewed predictor eligibility, potential leakage, exploratory data exposure, target population, temporal partitioning, label maturity, preprocessing, baseline validity and evaluation metrics.

Conducted preliminary training-only predictor variability and redundancy checks, together with numerical distribution comparisons between training and validation.

No critical implementation defects requiring immediate correction were identified. Methodological limitations and decisions are documented in `docs/methodological_audit.md`.

Existing partitions, predictors and model configurations were retained.

**Next step:** Feature importance analysis.

### Feature importance and interpretation

Completed logistic regression coefficient analysis and permutation importance for both optimized model configurations in `notebooks/02_feature_analysis.ipynb`.

Delivery promises and geographic predictors dominated predictive importance. Freight importance differed substantially between models, while purchase month exhibited negative importance in both. Several predictors showed negligible or zero importance.

No predictors were removed. Detailed results, visualizations, interpretations and methodological limitations are documented in the notebook.

**Next:** Feature ablation and sensitivity analysis.

### Feature ablation and sensitivity analysis 

Completed five targeted ablation experiments and one combined-removal experiment for both logistic regression and gradient boosting.

Provisionally reduced the feature set from 23 to 18 predictors by excluding four missingness indicators and maximum item weight as direct predictors. Both reduced models satisfied the predefined performance tolerances.

Identified a trade-off between ranking performance and probability accuracy when removing purchase month, and substantial model dependence on promised delivery duration.

Experimental design, results, decision criteria and interpretations are documented in `notebooks/02_feature_analysis.ipynb`.

**Next:** Additional feature engineering.

### Additional feature engineering

Constructed and evaluated freight share, product density and freight per item. Identified physically implausible density values and treated them as missing.

Provisionally retained freight share for logistic regression. No engineered predictors were retained for gradient boosting.

Detailed experiments and interpretations are documented in `notebooks/02_feature_analysis.ipynb`.

**Next:** Final hyperparameter optimization.

### Final hyperparameter optimization

Repeated hyperparameter optimization using the refined feature sets. Retained `C=10` for logistic regression and `max_leaf_nodes=7`, `min_samples_leaf=200` for gradient boosting.

Both models retain their previous hyperparameter configurations. Logistic regression remains the leading candidate.

**Next:** Probability calibration.

### External benchmarking and additional model comparison 

Reviewed external Olist late-delivery prediction projects to contextualize predictive performance and identify potential improvements.

External evidence regarding geographic distance and historical seller reliability was mixed. Additional feature engineering was deferred to avoid unnecessary scope expansion.

Implemented `train_random_forest.py` and `train_xgboost.py` using the existing preprocessing pipeline, chronological partitions and evaluation functions.

Created `notebooks/03_additional_model_comparison.ipynb` to compare all four model families using the original 23 predictors.

**Random Forest:** Evaluated nine hyperparameter configurations. The best configuration used `max_depth=10` and `min_samples_leaf=200`, improving validation AP from 0.0623 to 0.0709.

**XGBoost:** Evaluated 20 hyperparameter configurations across three successive experiments. The best configuration used `max_depth=2`, `min_child_weight=200` and `learning_rate=0.3`, with 100 trees.

Validation AP improved from 0.0668 to 0.1074, while the ROC-AUC generalization gap decreased from 0.2409 to 0.0523. Lower learning rates did not improve performance with the number of trees fixed.

**Consolidated validation results:** Using the original 23 predictors, hyperparameter optimization improved Average Precision from 0.1193 to 0.1207 for logistic regression, from 0.0668 to 0.1074 for XGBoost, from 0.0573 to 0.0899 for histogram gradient boosting, and from 0.0623 to 0.0709 for Random Forest.

Complete optimization results and consolidated comparisons are stored in `reports/random_forest_optimization.csv`, `reports/xgboost_optimization.csv` and `reports/optimized_model_comparison.csv`.

**Conclusion:** Restricting tree complexity improved validation performance and reduced generalization gaps. Logistic regression remains the leading model, with XGBoost emerging as the strongest alternative according to AP.

No further hyperparameter optimization or additional feature engineering is planned at this stage. Final candidate selection remains pending.

**Future extensions:** Geographic distance, time-aware historical seller reliability and more extensive hyperparameter optimization.

The test partition remains unevaluated.

**Next:** Complete the outstanding correction checklist for `02_feature_analysis.ipynb`, followed by probability calibration and remaining model evaluation.

### Feature analysis notebook completion and verification 

Completed all 11 items in the outstanding correction checklist for `notebooks/02_feature_analysis.ipynb`.

Improved the analytical narrative, clarified coefficient interpretation and permutation importance, implemented programmatic ablation acceptance decisions, and documented the rationale and limitations of additional feature engineering.

Added consolidated original-versus-refined model comparisons, training–validation generalization assessments and hyperparameter optimization visualizations.

**Generalization results:** Feature refinement preserved logistic regression's stable discrimination and reduced the ROC-AUC generalization gap for gradient boosting from 0.0517 to 0.0412.

**Feature verification:** Confirmed that all five excluded predictors are absent from both classifiers. Following preprocessing, logistic regression receives 182 transformed features and gradient boosting receives 181. Freight share is included exclusively in logistic regression.

Consolidated imports, removed hardcoded generalization metrics and improved formatting consistency throughout the notebook.

**Reproducibility:** Successfully restarted the kernel and executed the complete notebook without reported errors.

**Conclusion:** The feature analysis notebook is complete. Logistic regression remains the leading model candidate. No additional feature engineering or hyperparameter optimization is planned.

The test partition remains unevaluated.

**Next:** Probability calibration, including confirmation of the model configurations retained for subsequent evaluation.

### Probability calibration 
Created `notebooks/04_probability_calibration.ipynb` and reconstructed the three leading model configurations, reproducing their previously recorded validation performance.

Evaluated probability reliability using calibration bias, predicted-to-observed probability ratios, reliability diagrams, Brier score and log-loss.

**Uncalibrated results:** Logistic regression underestimated late-delivery risk across the full validation partition, with a mean predicted probability of 2.72% against an observed prevalence of 4.00%. XGBoost exhibited comparatively better calibration across most probability groups.

**Calibration experiments:** Fitted sigmoid and isotonic calibration mappings using May observations and evaluated their performance on June observations. Both methods deteriorated Brier score and log-loss across all three models. Late-delivery prevalence decreased substantially between May (6.56%) and June (1.16%), highlighting the challenges of temporal calibration.

**Purchase month sensitivity:** Removing purchase month substantially deteriorated probability accuracy in June across all three models, supporting its retention.

**Decision:** Retain the uncalibrated probability estimates and existing predictor configurations for all three candidate models.

**Limitations:** The calibration evaluation period contained only 71 positive observations. Both calibration subsets previously informed model development, and historical outcome availability remains a methodological limitation.

Analytical results, visualizations and methodological interpretations are documented in the notebook, with numerical results exported to four CSV reports.

**Reproducibility:** Successfully restarted the kernel and executed the complete notebook without reported errors.

The test partition remains unevaluated.

**Next:** Operational threshold and capacity analysis.

### Operational threshold and capacity analysis

Completed `notebooks/05_operational_evaluation.ipynb`, evaluating the three retained model configurations through discrimination analysis, probability threshold analysis, operational capacity analysis and confusion matrices.

**Threshold analysis:** The default classification threshold of 0.50 produced no positive classifications for any model. Model-specific maximum-F1 thresholds were 0.0527 for logistic regression, 0.0482 for gradient boosting and 0.0861 for XGBoost. Logistic regression achieved the highest maximum F1 (0.2054).

**Operational capacity analysis:** Evaluated intervention capacities of 1%, 5%, 10%, 20% and 30%, including comparisons against random selection and the promised-days heuristic. Logistic regression performed best at capacities of 5%–30%, while XGBoost performed best at 1%.

At 10% capacity, logistic regression identified 182 of 514 actual late deliveries among 1,285 flagged orders, achieving Precision@10% = 14.16%, Recall@10% = 35.41%, and Lift@10% = 3.54.

**Limitations:** Intervention capacities are hypothetical. Intervention costs, effectiveness and financial benefits remain unknown. Capacity-based evaluation uses retrospective ranking across the complete validation partition. Maximum-F1 thresholds were selected and evaluated on the same validation data.

**Results persistence:** Numerical results are exported to `reports/threshold_analysis.csv`, `reports/threshold_operating_points.csv` and `reports/operational_capacity_metrics.csv`.

**Reproducibility:** Consolidated imports, improved repeated-execution safety and successfully restarted the kernel and executed the analytical notebook without reported errors.

**Conclusion:** Logistic regression remains the leading candidate based on discrimination and operational prioritization performance. Final model selection remains pending statistical comparison, error analysis and temporal robustness assessment.

The test partition remains unevaluated.

**Next:** Error analysis and temporal robustness assessment.

### Error analysis and temporal robustness

Completed `notebooks/06_error_analysis_and_robustness.ipynb`, evaluating prediction errors, subgroup reliability, temporal performance and periodic intervention allocation across the three retained model configurations.

**Prediction error analysis:** Higher freight costs were consistently associated with greater intervention prioritization across all three models. Missed late deliveries exhibited lower median freight costs than correctly identified late deliveries.

**Subgroup reliability:** Evaluated performance across freight cost, promised delivery duration and geographic subgroups. Logistic regression exhibited substantial geographic disparities in recall, identifying 47.48% of interstate late deliveries but only 2.19% of intrastate late deliveries. Gradient boosting demonstrated greater geographic stability despite weaker aggregate performance.

**Temporal robustness:** Monthly and weekly analyses revealed substantial changes in observed prevalence and probability reliability. Late-delivery prevalence peaked at 12.13% during the week beginning May 14, 2018. All three models substantially underestimated this increase.

**Historical context:** Documented the Brazilian truck drivers' strike beginning May 21, 2018, as a potential contributor to temporal instability. No causal relationship was established, and no observations were excluded.

**Operational robustness:** Weekly intervention allocation reduced precision and recall across all three models relative to global allocation. Logistic regression retained the strongest performance, although its recall decreased from 35.41% to 27.82%.

**Limitations:** Subgroup comparisons remain exploratory, several weekly cohorts contain few positive observations, and statistical uncertainty has not yet been quantified. Periodic intervention allocation remains a retrospective simulation.

**Implementation and reproducibility:** Introduced a reusable subgroup evaluation function, consolidated imports, removed duplicated code and successfully executed the analytical notebook. Eight numerical summary reports were exported to the existing `reports` directory.

**Conclusion:** Logistic regression remains the leading candidate, although substantial subgroup and temporal reliability limitations have been identified.

The test partition remains unevaluated.

**Next:** Statistical uncertainty and model comparison.

### Statistical uncertainty and model comparison

Completed `notebooks/07_statistical_uncertainty.ipynb`, quantifying uncertainty surrounding discrimination, probability accuracy and operational performance across the three retained model configurations.

**Standard bootstrap:** Estimated 95% confidence intervals for six performance metrics using 2,000 individual-order bootstrap iterations. Paired comparisons favored logistic regression over gradient boosting across all six metrics and over XGBoost across four metrics.

**Temporal sensitivity:** Conducted 2,000 weekly block bootstrap iterations to investigate sensitivity to within-week dependence. Confidence interval widths increased across all models and metrics, with approximately eightfold increases for Brier score and log-loss.

**Paired model comparisons:** Logistic regression retained favorable confidence intervals for precision and recall at the 10% intervention capacity relative to both competing models under both resampling methodologies. Evidence of superiority in probability accuracy was not robust to weekly block resampling.

**Limitations:** Uncertainty estimates are conditional on the fitted models. Weekly block resampling is restricted to nine temporal cohorts, assumes exchangeability between weeks and does not preserve between-week dependence. Confidence intervals are not adjusted for multiple comparisons.

**Implementation and reproducibility:** Implemented a reusable performance metric calculation function, reviewed the notebook and successfully executed all cells following a kernel restart. Four numerical summary reports were exported to the existing `reports` directory.

**Conclusion:** Logistic regression remains the leading candidate, with consistent exploratory statistical evidence supporting its operational advantage. Previously identified subgroup and temporal reliability limitations remain unresolved.

The test partition remains unevaluated.

**Next:** Final model selection and test evaluation.

### Repository audit and final pipeline consolidation

Conducted a repository-wide implementation audit before final test evaluation, examining duplicated preprocessing logic, model construction, dependency management, reproducibility, methodological consistency and potential leakage.

**Implementation changes:** Centralized the final preprocessing pipeline in `preprocess_data.py` and the final model constructor in `train_logistic_regression.py`. Integrated freight share calculation into the preprocessing pipeline, preserved the original 23-predictor implementation and guarded the historical logistic regression training workflow against execution during module import.

**Final model configuration:** Uncalibrated logistic regression with 19 predictors, L2 regularization, `C=10` and `max_iter=1000`. The pipeline requires 20 original input columns, including two auxiliary missingness indicators used for categorical preprocessing but excluded as direct predictors.

**Numerical equivalence:** Compared the centralized implementation against the historical Notebook 07 implementation using identical training and validation partitions. Both produced identical transformed matrices (64,053 × 182 and 12,845 × 182), identical transformed feature names and ordering, and identical predicted probabilities across all 12,845 validation orders. Maximum absolute numerical differences were zero.

**Operational equivalence:** Both implementations produced identical complete validation rankings and selected the same 1,285 orders at the 10% intervention capacity. All seven historical validation performance metrics were reproduced within an absolute tolerance of `1e-12`.

**Engineering verification:** Confirmed import safety, input column-order invariance, irrelevant column exclusion, rejection of missing required inputs, input preservation, independent model construction and correct handling of tested freight share edge cases. The original 23-predictor preprocessing pipeline remains functional.

**Historical consistency:** Verified that the guarded and original unguarded freight share calculations produce equivalent values across training and validation. Neither partition contains missing or non-positive total-cost denominators.

**Reproducibility:** Recorded Python 3.12.10 and pinned the installed versions of direct project dependencies in `requirements.txt`. Verification code and execution results are retained in `notebooks/verify_final_pipeline.ipynb`.

**Ordered partition identifier fingerprints (SHA-256):**

- Training: `2c45462ca3efcd1b0119265914fee8f4209424da59c4492ec6c07e121a0df7b4`
- Validation: `a9d882c53c4cebf1620652979c3b8cedbd664c4ae9e031c8fbd88e0c896c22b9`

**Limitations:** The fingerprints establish a reproducibility baseline but cannot independently verify historical row ordering. Clean-environment reproduction and nonessential repository cleanup remain deferred. Previously documented methodological limitations remain

**Dataset and partition fingerprints (SHA-256):**

- Processed dataset (`eda_orders.parquet`): `D4BD9590AD7F994321F73A820430B735D75FB3E8B0C6719E620A96308395B707`
- Ordered training identifiers: `2c45462ca3efcd1b0119265914fee8f4209424da59c4492ec6c07e121a0df7b4`
- Ordered validation identifiers: `a9d882c53c4cebf1620652979c3b8cedbd664c4ae9e031c8fbd88e0c896c22b9`

### Final model selection and held-out test evaluation

Completed the analytical evaluation in `notebooks/08_final_model_evaluation.ipynb`, assessing the frozen logistic regression model on the chronological test partition containing 12,507 orders and 601 late deliveries.

**Final model configuration:** Retained uncalibrated logistic regression with 19 predictors, L2 regularization, `C=10` and `max_iter=1000`. The model configuration and evaluation protocol were frozen before test-set evaluation. Historical validation performance was reproduced using the centralized pipeline.

**Predictive performance:** Test-set performance deteriorated substantially relative to validation. Average precision decreased from 0.1218 to 0.0802, ROC-AUC from 0.7630 to 0.6332, and recall at the 10% intervention capacity from 35.41% to 16.31%. Test Brier score and log loss were 0.0457 and 0.1912, respectively.

**Baseline comparison:** Logistic regression outperformed the constant-probability baseline but was inferior to the promised-days heuristic in discrimination and operational prioritization. The heuristic achieved average precision of 0.1317 and ROC-AUC of 0.7246.

**Operational performance:** At the 10% intervention capacity, logistic regression identified 98 late deliveries among 1,251 flagged orders, achieving precision of 7.83%, recall of 16.31% and lift of 1.63. The promised-days heuristic identified 211 late deliveries at the same capacity and outperformed logistic regression across all five evaluated intervention capacities.

**Probability reliability:** Mean predicted probability was 4.09%, compared with an observed late-delivery prevalence of 4.81%. Reliability analysis revealed risk underestimation across most probability groups and overestimation among the highest-scoring orders.

**Error analysis and subgroup reliability:** Identified substantial intervention allocation weaknesses among low-freight, short-promised-duration and intrastate orders. Recall was only 2.54% in the lowest freight-cost subgroup and 1.83% among intrastate orders. Similar within-group discrimination across geographic subgroups did not translate into comparable operational recall.

**Temporal robustness:** Performance deteriorated between July and August 2018. ROC-AUC decreased from 0.6532 to 0.5899, while observed late-delivery prevalence increased from 3.38% to 6.19%. Weekly intervention allocation produced nearly identical operational performance to global allocation.

**Statistical uncertainty:** Successfully completed 2,000 individual-order and 2,000 weekly block bootstrap iterations. Weekly block confidence intervals were wider across all six evaluated metrics. The 95% recall confidence interval increased from 13.64%–19.42% under individual-order resampling to 12.56%–27.07% under weekly block resampling.

**Implementation:** Centralized `evaluate_subgroups()` and `calculate_metrics()` in `model_evaluation.py` to support reusable evaluation procedures and avoid duplicating notebook-local functions.

**Results persistence:** Added export procedures for 17 test-set CSV reports in the existing `reports` directory, preserving numerical results, bootstrap samples and confidence intervals separately from validation outputs.

**Limitations:** The evaluation is retrospective and restricted to delivered orders. Historical exploratory exposure to the complete dataset, retrospective label availability, assumed prediction-time feature availability and relatively short chronological evaluation periods limit the strength of generalization claims. Repeated development decisions using a single validation partition may have contributed to selection overfitting. Bootstrap estimates remain conditional on the fitted model, and weekly block resampling is restricted to ten temporal cohorts. Comparisons against the promised-days heuristic are descriptive rather than paired statistical comparisons.

**Conclusion:** The final logistic regression model failed to demonstrate robust operational superiority over the promised-days heuristic on held-out test data. Operational deployment of the selected ML model is not recommended based on the available evidence. The heuristic represents a stronger candidate for prospective evaluation. No model optimization or reselection was conducted using test-set results.

**Next:** Complete repository cleanup, verify integration of the centralized evaluation functions, finalize project documentation and determine the scope of a potential technical deployment demonstration.

### Final model evaluation

Completed Notebook 08 and the final held-out test evaluation
of the frozen logistic regression model.

**Model configuration:** Uncalibrated logistic regression,
19 predictors, L2 regularization, C=10, max_iter=1000.

**Test population:** 12,507 orders, including 601 late
deliveries (4.81% prevalence).

**Predictive performance:** Average precision decreased from
0.1218 during validation to 0.0802 during testing. ROC-AUC
decreased from 0.7630 to 0.6332. Test Brier score and log
loss were 0.0457 and 0.1912, respectively.

**Operational performance:** At the 10% intervention capacity,
logistic regression identified 98 late deliveries, achieving
7.83% precision, 16.31% recall and 1.63 lift. The promised-days
heuristic identified 211 late deliveries and outperformed
logistic regression across all evaluated capacities.

**Probability reliability:** The model underestimated overall
late-delivery risk and overestimated risk among the
highest-scoring orders.

**Subgroup performance:** Substantial intervention allocation
weaknesses were identified among low-freight, short-promised-
duration and intrastate orders.

**Temporal robustness:** Performance deteriorated between
July and August 2018. Weekly intervention allocation did
not materially improve operational performance.

**Statistical uncertainty:** Completed 2,000 individual-order
and 2,000 weekly block bootstrap iterations. Weekly block
confidence intervals were wider across all six metrics,
indicating sensitivity to temporal variation.

**Implementation:** Centralized evaluate_subgroups() and
calculate_metrics() in model_evaluation.py.

**Results persistence:** Implemented export procedures for
17 test-set CSV reports, separately from validation results.

**Methodological limitations:** Documented retrospective
label availability, earlier exploratory exposure to the
complete dataset, assumed prediction-time feature availability,
potential validation selection overfitting and limited
temporal coverage.

**Conclusion:** The final logistic regression model failed
to demonstrate operational superiority over the promised-days
heuristic. Operational deployment of the ML model is not
recommended. The frozen model configuration remains unchanged,
and no test-driven optimization was conducted.

**Status:** Final analytical evaluation completed.

**Next steps:** Repository cleanup, final documentation
and a decision regarding technical deployment demonstration.

### Final model serialization

Implemented `save_final_model.py` to reproducibly fit and
serialize the frozen logistic regression pipeline using
training data only.

The serialized artifact includes feature engineering,
preprocessing and the fitted classifier.

Artifact: `models/final_logistic_regression.joblib`

Verification:
- Successful serialization and reload.
- Exact prediction equivalence across 12,845 validation orders.
- No changes to the frozen model configuration.
- No additional test-set evaluation.

The generated model artifact is excluded from Git and can
be reproduced using `python save_final_model.py`.

Serialization establishes technical inference reproducibility,
not operational suitability or deployment approval.

### Automated pipeline tests

Implemented five automated tests in
`tests/test_final_pipeline.py` covering:

- Freight-share calculation and denominator handling.
- Missing values and unseen categorical levels.
- Independent model instances and fitted state.
- Evaluation metric correctness and consistency.
- Serialization and reload prediction equivalence.

All five tests passed in 2.39 seconds using Python 3.12.10
and pytest 9.2.0.

Tests use synthetic data and temporary model artifacts,
independently of the original Olist dataset.

Execution command: `python -m pytest tests -v`

Added pytest and joblib as explicit dependencies and
excluded pytest-generated cache files from Git.

Status: Version 1 automated testing requirement completed.

### 2026-12-01 — Repository cleanup and release preparation

Completed the remaining repository cleanup following
the final held-out test evaluation.

Engineering changes:
- Reused centralized evaluation functions in Notebooks 06 and 07.
- Introduced independent preprocessing instances in historical
  training scripts.
- Anchored evaluation report paths to the repository directory.
- Clarified historical and adopted SQL partition definitions.
- Updated Git exclusions for generated datasets, model artifacts,
  notebook checkpoints and test caches.

Documentation:
- Created the public-facing README covering the business problem,
  methodology, final results, limitations and reproduction workflow.
- Distinguished historical and final model configurations.
- Documented dataset attribution and licensing conditions.

Reproducibility:
- Verified SQL dataset regeneration in the existing environment.
- Restored the original analytical dataset to preserve row ordering.
- Completed dependency consistency and automated test checks.

Remaining limitations:
- Clean-environment reproduction has not been independently verified.
- Regenerated dataset ordering may affect tied-score selection.
- Historical Git commits retain the derived dataset.

No additional model development or test-driven optimization
was performed.

Status: Version 1 prepared for publication.
Next action: GitHub publication.