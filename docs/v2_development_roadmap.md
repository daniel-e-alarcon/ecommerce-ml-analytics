# Olist e-commerce portfolio — Version 2 development roadmap

**Date:** 25 November 2026  
**Status:** Deferred-work register; not a commitment to implement every optional idea.  
**Purpose:** Preserve all unresolved methodological questions, extended analytical experiments and original engineering objectives while prioritizing publication of Version 1 and job applications.

## 1. Relationship to Version 1

Version 1 retains a bounded retrospective audit, feature importance, targeted ablations, two or three engineered-feature experiments, model tuning, calibration, capacity analysis, subgroup errors, bootstrap intervals, reproducible pipeline, essential tests and professional publication. These are not deferred wholesale. See v1_release_plan.md for the authoritative checklist.

This roadmap records the deeper work beyond that minimum. If V1 resolves an item, record evidence and close it rather than repeating the analysis. Validity-critical defects discovered before V1 publication must be corrected or appropriately qualify claims; do not defer them simply because they appear here. Known limitations are not necessarily confirmed defects.

## 2. Retrospective methodological backlog

| ID | Issue | Extended investigation / completion evidence | Priority |
|---|---|---|---|
| R1 | Full-dataset EDA and possible exploratory leakage | Audit original notebook and feature decisions in V1; if residual concerns remain, document exposure and seek genuinely independent confirmation where feasible. Training-only reruns cannot undo prior knowledge. | High if consequential |
| R2 | Historical checkout availability | Extend provenance review of promise, payment, seller routing, shipping quote, order contents and static catalog data. Obtain point-in-time evidence if available; run broader sensitivity comparisons. Historical dataset may not establish availability. | High |
| R3 | Delivered-only selection | Extend exclusion counts to characteristics and temporal patterns; investigate selection bias and representativeness. Consider alternative targets covering cancellation/non-delivery only as a separately specified problem. | High |
| R4 | Historical label maturity | Design strict as-of training policy and compare with retrospective matured-label design. 226 of 64,053 training orders were unresolved on May 1, 2018. Consider censoring/selection effects rather than blindly dropping rows. | High |
| R5 | Single validation window | Implement multiple chronological development folds with appropriate embargo and label availability; compare stability of model/feature choices. | High |
| R6 | Temporal distribution shifts | Extend analysis of covariate, prevalence and conditional relationship shifts; investigate boosting's train/validation gap without assuming a single cause. | High |
| R7 | Predictor relationships | Deeper nonlinear and multivariate exploration, redundancy, collinearity and missingness patterns. Do not use automatic correlation or significance cutoffs. | Medium |
| R8 | EDA uncertainty | Review descriptive claims and add uncertainty where meaningful; avoid causal interpretations and unnecessary hypothesis tests. | Medium |
| R9 | Preprocessing edge cases | Expand tests of structural null precedence, nullable Booleans, unknown/rare categories, constants, extreme values, zero versus missing, finite outputs and training-only fitting. | Medium |
| R10 | Evaluation edge cases | Expand tests for AP, ties, top-k rounding, constant scores, invalid probabilities, reproducibility and partition integrity. | Medium |
| R11 | Business success criteria | Refine capacity scenarios and practical minimum performance; use actual cost/benefit data only if available. No invented ROI. | Medium |
| R12 | Experiment tracking | Record feature-set identity, split, parameters, seed, convergence, metrics and provenance in structured records as experiment volume grows. Existing CSV approach adequate at small scale. | Low–medium |

## 3. Extended analytical experiments

| ID | Area | Deferred work |
|---|---|---|
| A1 | Feature importance | Stability across temporal folds and model families; correlated/grouped permutation importance; more detailed encoded-level interpretation. SHAP optional if it adds value. |
| A2 | Feature selection and ablation | Broader feature-family comparisons, redundancy and stability analysis; evaluate uncertain checkout features and calendar effects beyond V1 experiments. |
| A3 | Feature engineering | Expand beyond V1 candidates: freight share, density, geographic distance (if reliable geolocation and checkout eligibility), nonlinear transformations and interactions. Preserve denominator/zero/missing rules and validate improvements. |
| A4 | Model refinement | Retune after meaningful feature or validation changes; investigate learning curves, additional regularization and class weighting only if diagnostics justify them. Additional algorithms require a concrete rationale. |
| A5 | Temporal validation | Rolling/expanding development windows; evaluate robustness to changing prevalence and label availability. |
| A6 | Calibration | More detailed temporal/cohort calibration and recalibration experiments if needed; separate calibration fitting and evaluation. |
| A7 | Operational utility | Expanded capacity and threshold scenarios, workload tradeoffs, sensitivity to costs if credible cost information becomes available. |
| A8 | Error analysis | Broader time, region, category, delivery promise and order-characteristic cohorts; assess sparse-group uncertainty and stability. |
| A9 | Statistical uncertainty | Paired comparisons, dependence-aware resampling, sensitivity of intervals to temporal clustering and uncertainty in model differences. Avoid claims of significance from numerical improvements alone. |
| A10 | Final comparison | Compare revised models on development data, justify improvements relative to V1 and document tradeoffs, failures and negative findings. |

Class imbalance alone does not justify SMOTE or oversampling. PCA, deep learning, exhaustive tuning, numerous additional algorithms, SHAP and MLflow are not mandatory. Causal inference is outside the current predictive design. Add techniques only when they solve a concrete analytical problem or demonstrate a relevant competency.

## 4. Engineering and original charter deliverables

| ID | Deliverable | Scope / evidence |
|---|---|---|
| E1 | FastAPI prediction service | Validated input schema, prediction endpoint using saved complete pipeline, error handling, tests and local usage instructions. |
| E2 | Docker | Reproducible container build and execution; verify predictions and document commands. |
| E3 | Hosted demonstration | Functioning deployed API or small application with documented access and limitations. A local API is not a hosted demonstration. Choose hosting proportionate to cost and benefit. |
| E4 | Monitoring | Input schema/quality, feature and prediction distributions, drift and delayed outcomes; document alert assumptions. Distinguish historical simulation from live monitoring. |
| E5 | Expanded automated testing | Data integrity, feature construction, preprocessing edge cases, metric behavior, persistence, API and end-to-end checks. |
| E6 | Reproducibility and experiment management | Strengthen dependency locking, structured configuration/provenance, repeatable execution and artifact handling as needed. Optional CI or experiment tracking tools only with demonstrated benefit. |
| E7 | Communication | Update README, architecture description and professional case study with new evidence; preserve V1 results and explain changes. |

FastAPI, Docker, functioning hosted demonstration and basic monitoring are original charter objectives deferred from the first release, not canceled. Enterprise-scale infrastructure, Kubernetes, microservices and distributed computing remain outside scope.

## 5. Independent evaluation after V1

Once V1 test results have been examined, July–August 2018 cannot be treated as a fresh independent holdout for changes informed by those results. Re-scoring it is possible for transparent historical comparison, but must be labeled accordingly. Use development data for V2 selection and seek a genuinely independent cohort if feasible. Do not invent new data or imply that a previously examined cohort is untouched. If no independent cohort exists, explicitly qualify the evidence.

## 6. Prioritization after publication

First review unresolved validity and reliability findings from V1 (R1–R6). Then select analytical experiments based on observed weaknesses and interview relevance. Introduce engineering components incrementally. Do not assume every backlog item is necessary for employment or must precede the next portfolio project.

At the V1 release checkpoint, update this register with actual findings and completed items, mark deferred work explicitly, and choose the next bounded milestone. Maintain job applications in parallel. Keep a record of decisions and Git commits in the project progress log.

Basis: original charter, modeling specification, methodological review watchlist and 25 November release discussion. Priorities and extended experiment choices are recommendations, not verified findings or fixed V2 deadlines. Some work may become unnecessary after V1 results; the roadmap preserves it for explicit review rather than silent omission.
