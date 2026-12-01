# Olist e-commerce portfolio — Version 1 release plan

**Date:** 25 November 2026  
**Status:** Agreed release direction; execution details below are the working plan.  
**Purpose:** Authoritative execution checklist until first public release.

## 1. Release objective

Publish a substantial, reproducible applied data science portfolio on GitHub and begin job applications. Continue development in parallel with applications. Retain core analytical competencies while limiting experiment volume and deferring production engineering to Version 2. The original charter's 60–90 focused-hour budget remains a planning constraint, not a verified remaining-time estimate.

The task is prediction of late delivery at completed checkout, conditional on eventual delivery. The unit is one order. Late means actual delivery calendar date exceeds estimated delivery calendar date. Historical checkout availability is assumed rather than independently verified.

## 2. Starting position

Phases 1–4 and initial Phase 5 implementation are recorded as completed. The analytical dataset contains 96,470 eligible orders, 6,534 late. The initial 23 predictors become 186 encoded columns using training-only preprocessing. The chronological design is:

| Partition | Purchase period | Orders | Late orders | Late rate |
|---|---|---:|---:|---:|
| Training | Jan 2017–Mar 2018 | 64,053 | 5,110 | 7.98% |
| Embargo | Apr 2018 | Excluded | — | — |
| Validation | May–Jun 2018 | 12,845 | 514 | 4.00% |
| Test | Jul–Aug 2018 | 12,507 | 601 | 4.81% |

Orders outside these windows are excluded. The test cohort has not been used for formal model evaluation, but earlier full-dataset EDA requires an audit before claiming independence.

Initial logistic regression validation AP = 0.1193, ROC-AUC = 0.7652, Brier = 0.0372, Precision@10% = 13.70%, Recall@10% = 34.24%. The 12-configuration gradient boosting search improved AP from 0.0573 to 0.0899 (7 leaves, minimum 200 samples per leaf). These are preliminary validation results, not final test results or proof of optimality.

## 3. Execution checklist

| Status | Step | Task | Completion evidence |
|---|---:|---|---|
| Done | 1 | Initial models and comparison | Constant prevalence, promised-days heuristic, logistic regression and histogram gradient boosting; shared evaluation and training/validation comparison. |
| Done | 2 | Preliminary gradient boosting grid search | 12 configurations evaluated; record results and generalization gap. |
| Next | 3 | Logistic regression C search | Bounded regularization search, same split and predictors; record convergence, parameters and metrics. Document both searches and commit. |
| Pending | 4 | Retrospective methodological audit | Complete Section 4; resolve consequential validity defects before proceeding. |
| Pending | 5 | Feature importance and interpretation | Logistic coefficients and held-out permutation importance at original-feature level; interpret correlations and categorical encoding cautiously. |
| Pending | 6 | Targeted feature ablation and selection | Approximately three predefined removal experiments; compare with unchanged reference using validation. |
| Pending | 7 | Limited additional feature engineering | Evaluate two or three meaningful predictors, with explicit definitions and eligibility checks. |
| Pending | 8 | Final model refinement and comparison | Retune only as justified by feature changes; choose candidate using AP, calibration, operational utility, stability and simplicity. |
| Pending | 9 | Calibration and operational evaluation | Reliability diagram, Brier/log-loss, review capacities 5%, 10%, 20%; choose decision rule on development data. |
| Pending | 10 | Subgroup and temporal error analysis | A few meaningful cohorts with sample sizes, prevalence and performance; identify failure modes. |
| Pending | 11 | Freeze and serialize final pipeline | Freeze predictors, fitted preprocessing/model, calibration and decision rule; save complete pipeline with joblib; verify reload prediction equivalence. |
| Pending | 12 | Final test evaluation and uncertainty | Evaluate frozen approach once as confirmatory assessment if audit supports independence; report metrics, calibration, operational results and bootstrap intervals. |
| Pending | 13 | Tests, reproducibility, README and publication | Essential tests, clean script entrypoints, reproducible instructions, limitations and case study; publish GitHub and begin/continue applications. |

Steps 1–2 refer to completed experiments, not verified Git commits. Steps 3–13 remain outstanding unless subsequently evidenced. Keep documentation and commits incremental; do not wait until Step 13. Run correctness checks before test evaluation even though final packaging occurs at Step 13.

## 4. Bounded retrospective audit (Step 4)

| Check | Minimum action and decision |
|---|---|
| Exploratory leakage | Inspect original EDA notebook and feature selection notes for decisions influenced by July–August outcomes. Distinguish descriptive inspection from outcome-informed selection. Rerunning EDA cannot erase prior exposure. If consequential, revise evaluation design or qualify independence claims. |
| Checkout-time eligibility | Inspect SQL and source semantics for delivery promise, payment, seller assignment, shipping quote, order contents and catalog snapshots. SQL establishes provenance, not historical availability. Identify uncertain predictors for ablation; remove confirmed unavailable predictors. |
| Delivered-only selection | Quantify canceled, unavailable, undelivered and otherwise unlabelable exclusions; explain denominator and conditional target P(late given delivered, X). Do not claim risk for all placed orders. |
| Label maturity | Verify/document 226 training orders (0.35%) unresolved at hypothetical May 1 cutoff. Retrospective matured-label evaluation is not a strictly executable historical deployment simulation. Defer full as-of sensitivity unless needed for validity. |
| Feature relevance and redundancy | Review existing missingness, variance, correlations and nonlinear associations using development data. Do not automatically discard weak univariate or correlated features. |
| Preprocessing | Check training-only fitting, structural null precedence, nullable Booleans, unseen categories, finite outputs and constant/near-constant predictors. |
| Temporal shift | Review prevalence and predictor distribution differences and the boosting generalization gap; distinguish evidence from hypotheses. |
| Evaluation correctness | Verify AP terminology, probability validity, top-k rounding and tie handling, constant-score behavior and partition integrity. |
| Business usefulness | Explain hypothetical review capacity and practical tradeoffs; no invented costs, savings or commercial success threshold. |

Inspect the actual EDA notebook (confirm filename locally), docs/feature_selection.md, sql/06_build_eda_orders.sql, split_data.py, preprocessing and evaluation scripts. Existing records do not certify every check. Aim for a bounded review, not a full rebuild; stop and resolve any consequential defect. Record findings, evidence, decisions and deferred issues in the progress log.

## 5. Experiment boundaries and decision rules

Use the existing chronological development split unless the audit establishes a consequential reason to change it. Validation contains only 514 positives; repeated adaptive searches can overfit this period. Pre-specify experiments and retention criteria before running them; do not use test outcomes.

Candidate ablations: remove promised_days, remove has_boleto_payment, remove calendar features. Adjust only if audit evidence warrants it. Feature importance is diagnostic, not proof that removing a feature helps; evaluate removal by retraining. Coefficients and permutation importance are not causal effects.

Candidate engineered predictors: freight_share, product density, and one geographic/promise interaction if feasible. Specify denominators, zero/missing handling and checkout eligibility. Use the existing feature set as reference. A provisional practical retention criterion is AP improvement of at least 0.005 or a meaningful probability/operational improvement without material deterioration elsewhere; agree the exact rule before experiments. This is not a significance threshold. Do not retain changes merely for tiny metric gains. Record negative results. No obligation to retain any new feature.

Use AP as primary ranking metric; Brier and Precision/Recall@10% as other primary metrics. Secondary: ROC-AUC, log-loss, reliability diagram, lift and conventional precision/recall/F1 at a validation-selected threshold. Report prevalence. Distinguish fixed thresholds from cohort-relative top-k ranking. Recalibration only if justified and with separate fitting/evaluation data or appropriate temporal resampling.

Subgroup analysis: choose a few relevant cohorts (e.g., purchase month, geography, delivery promise) before final test. Report subgroup size and positive counts; avoid strong claims from sparse cohorts. Bootstrap key test metrics with a documented seed, resampling unit and interval method; acknowledge temporal dependence and limited coverage. More extensive inference belongs to V2.

## 6. Pre-test gate and release criteria

Before opening final test performance, document the audit outcome and any limitations to independence; confirm eligible predictors, split and training-only preprocessing; finish development experiments; freeze model, parameters, feature definitions, calibration, threshold/capacity rule and planned metrics. Verify saved/reloaded pipeline equivalence and essential correctness checks. If independence is compromised, do not present the test as pristine; seek independent evaluation if feasible or label the results appropriately.

Minimum software hygiene: approximately 4–5 targeted pytest smoke tests covering schema/missing values, unseen categories, transformation behavior, metrics/top-k and prediction/reload consistency. Use existing scripts and dependencies where possible; no speculative architecture. Record dependencies, commands, source data acquisition and SQL extraction. Keep raw data, credentials and unnecessary large artifacts out of Git; provide reproducible generation instructions for artifacts not committed.

Public README/case study: business question, dataset and conditional population, SQL/feature pipeline, temporal split, baselines, feature experiments, model choice, discrimination, calibration, operational results, uncertainty, limitations and V2 roadmap. Distinguish observations, interpretations and decisions. No causal or live-deployment claims. A reproducible local prediction pipeline is sufficient for V1.

Publication is the release milestone, not completion of every original charter objective. FastAPI, Docker, hosted demonstration, monitoring and extended analytical experiments are deferred to V2, not canceled.

## 7. Continuity and change control

Save this as docs/v1_release_plan.md. Keep docs/project_progress.md as the execution record and v2_development_roadmap.md as the deferred-work register. At the start of each new project conversation consult these records; at each substantive checkpoint update status, evidence, next action and commit recommendation. Scope changes require a documented reason and explicit user agreement. Do not reopen completed phases without evidence or silently add/drop deliverables.

**Immediate next action:** complete the bounded logistic regression C search, then document and commit the preliminary optimization experiments.

Basis: project charter (29 Oct), modeling specification (16 Nov), Phase 5 implementation notes, methodological watchlist (24 Nov), and agreed release discussion (25 Nov). The precise retention threshold, subgroup choices and bootstrap design are implementation decisions still to be confirmed. No outstanding audit or test is represented as completed.

**Status:** Historical release plan. Version 1 implementation
and local verification completed on 1 December 2026.
Public release pending. See `project_progress.md` for
execution records and final outcomes.