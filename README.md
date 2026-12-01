# E-commerce Late Delivery Prediction

An applied data science project investigating whether
machine learning can identify orders at elevated risk of
late delivery using information assumed to be available
at completed checkout.

## Executive summary

This project develops and evaluates a machine learning
pipeline using historical Brazilian e-commerce data from
Olist.

The analysis combines relational data processing in SQL,
exploratory data analysis, feature engineering, predictive
modeling, probability calibration, operational evaluation,
subgroup analysis and statistical uncertainty estimation.

Logistic regression was selected using chronological
validation data. However, its performance deteriorated
on the held-out test period, where a simple delivery-promise
heuristic achieved superior ranking and operational
performance.

The findings demonstrate the importance of temporal
validation, competitive baselines and operational
evaluation before recommending model deployment.

**Final decision:** The selected machine learning model
is not recommended for operational deployment.

## 1. Business problem

Late deliveries can negatively affect customer experience
and create additional operational demands.

The objective is to investigate whether order-level
information can identify elevated delivery risk at
completed checkout, allowing a hypothetical operations
team to prioritize orders for review.

The operational evaluation assumes limited intervention
capacity, with particular emphasis on reviewing the
highest-risk 10% of orders.

No actual intervention effects, financial savings or
commercial benefits are estimated.

## 2. Dataset

The project uses the publicly available Brazilian
E-Commerce Public Dataset by Olist:

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The source consists of nine relational CSV files covering
orders, customers, products, sellers, payments, order
items, reviews, geolocation and product category
translations.

SQL aggregation and eligibility filtering produce an
analytical dataset containing:

- 96,470 delivered orders.
- 6,534 late deliveries.
- Approximately 6.77% overall late-delivery prevalence.

The unit of analysis is one order.

Late delivery is defined as an actual delivery calendar
date later than the estimated delivery calendar date.

The prediction target is conditional on eventual delivery.
Cancelled, undelivered and otherwise ineligible orders
are excluded.

## 3. Data preparation

DuckDB SQL scripts implement relational integrity checks,
temporal validation, predictor feasibility assessment,
order-level aggregation and analytical dataset validation.

Order-level predictors describe:

- Delivery promise duration.
- Order contents and monetary value.
- Freight costs and product characteristics.
- Customer and seller geography.
- Purchase timing.
- Payment characteristics.

Preprocessing includes structural missingness handling,
numerical imputation, scaling, categorical encoding and
freight-share feature engineering.

All fitted preprocessing operations use training data only.

The final model uses 19 predictors, including one
engineered predictor. Two additional original input
columns are required for structural missingness handling
but are not direct model predictors.

## 4. Evaluation design

A chronological partitioning strategy is used instead
of a random train-test split.

| Partition | Purchase period | Orders | Late orders | Prevalence |
|---|---|---:|---:|---:|
| Training | Jan 2017 - Mar 2018 | 64,053 | 5,110 | 7.98% |
| Embargo | Apr 2018 | Excluded | - | - |
| Validation | May - Jun 2018 | 12,845 | 514 | 4.00% |
| Test | Jul - Aug 2018 | 12,507 | 601 | 4.81% |

Orders outside these periods are excluded from modeling.

The April embargo reduces, but does not eliminate,
historical label maturity concerns.

The test partition is held out from model fitting and
selection, although its observations were included in
initial full-dataset exploratory analysis.

## 5. Model development

The modeling workflow investigates:

- Constant-probability baseline.
- Promised-days ranking heuristic.
- Logistic regression.
- Histogram gradient boosting.
- Random forest.
- XGBoost.

Development includes bounded hyperparameter searches,
feature ablation, additional feature engineering,
comparative probability calibration and operational
performance assessment.

The selected final configuration is:

| Component | Configuration |
|---|---|
| Model | Logistic regression |
| Regularization | L2 |
| C | 10 |
| Maximum iterations | 1,000 |
| Direct predictors | 19 |
| Probability calibration | Uncalibrated |
| Primary operational capacity | 10% |

The final configuration differs from the initial
23-predictor logistic regression with C=1.

The final pipeline is centralized in reusable Python
functions rather than reconstructed independently for
final evaluation and serialization.

## 6. Final results

### 6.1 Predictive performance

| Model | Test AP | Test ROC-AUC | Test Brier | Test log loss |
|---|---:|---:|---:|---:|
| Constant probability | 0.0481 | 0.5000 | 0.0468 | 0.2006 |
| Promised-days heuristic | 0.1317 | 0.7246 | - | - |
| Logistic regression | 0.0802 | 0.6332 | 0.0457 | 0.1912 |

AP denotes average precision.

The promised-days heuristic ranks orders by ascending
promised delivery duration. It does not produce
probability estimates, so probability-based metrics
are not reported.

The selected logistic regression achieved validation
AP of 0.1218 and ROC-AUC of 0.7630. Both metrics
deteriorated on the subsequent test period.

### 6.2 Operational performance

At a 10% intervention capacity:

| Method | Late orders identified | Precision | Recall | Lift |
|---|---:|---:|---:|---:|
| Random selection (expected) | 60.1 | 4.81% | 10.00% | 1.00 |
| Promised-days heuristic | 211 | 16.87% | 35.11% | 3.51 |
| Logistic regression | 98 | 7.83% | 16.31% | 1.63 |

The logistic regression model improves on random
selection but fails to outperform the promised-days
heuristic.

The heuristic also outperforms logistic regression
across all evaluated intervention capacities:
1%, 5%, 10%, 20% and 30%.

### 6.3 Probability reliability

The final model underestimates overall test-set
late-delivery prevalence while overestimating risk
among the highest-scoring orders.

Calibration performance is evaluated using reliability
diagrams, Brier score and log loss.

No recalibration is performed using test outcomes.

### 6.4 Subgroup and temporal robustness

Subgroup evaluation identifies substantial intervention
allocation weaknesses among low-freight orders,
short-promised-duration orders and intrastate orders.

Test-set discrimination and operational recall
deteriorate between July and August 2018.

Allocating intervention capacity separately by purchase
week does not materially improve the number of late
deliveries identified.

These findings indicate limited temporal robustness
and heterogeneous operational performance.

### 6.5 Statistical uncertainty

Uncertainty is evaluated using 2,000 individual-order
bootstrap iterations and 2,000 weekly block bootstrap
iterations.

| Metric | Test estimate | Individual 95% CI | Weekly block 95% CI |
|---|---:|---|---|
| Average precision | 0.0802 | 0.0696-0.0969 | 0.0617-0.1005 |
| ROC-AUC | 0.6332 | 0.6140-0.6533 | 0.5943-0.6690 |
| Brier score | 0.0457 | 0.0424-0.0489 | 0.0259-0.0647 |
| Log loss | 0.1912 | 0.1795-0.2027 | 0.1212-0.2589 |
| Precision@10% | 0.0783 | 0.0639-0.0935 | 0.0593-0.0952 |
| Recall@10% | 0.1631 | 0.1364-0.1942 | 0.1256-0.2707 |

Weekly block intervals are wider across all six metrics,
indicating sensitivity to temporal variation.

The intervals are conditional on the fitted model and
do not incorporate model training or selection
uncertainty.

The comparison against the promised-days heuristic
is descriptive rather than a formal paired
test-set significance assessment.

## 7. Conclusions and limitations

The final model does not demonstrate operational
superiority over the simpler promised-days heuristic.

Consequently, the machine learning model is not
recommended for operational deployment. The heuristic
represents a candidate for further prospective
evaluation rather than an established intervention
policy.

Important limitations include:

- Retrospective selection of eventually delivered orders.
- Assumed rather than independently verified historical
  checkout-time predictor availability.
- Retrospective use of matured delivery labels.
- Initial exploratory exposure to the full dataset.
- Potential selection overfitting to a single validation
  period.
- Limited temporal coverage and few weekly bootstrap
  blocks.
- No direct evidence of intervention effectiveness.
- Potential changes in tied-score selection when the
  processed dataset is regenerated, because the
  historical SQL export does not enforce row ordering.

The final test results are retained without test-driven
model optimization.

## 8. Repository structure

```text
ecommerce-ml-analytics/
├── data/                 # Local datasets, excluded from Git
├── docs/                 # Methodology and development records
├── models/               # Generated model artifact
├── notebooks/            # Analytical workflow
├── reports/              # Generated evaluation results
├── sql/                  # SQL validation and extraction
├── tests/                # Automated correctness tests
├── preprocess_data.py
├── split_data.py
├── model_evaluation.py
├── evaluate_baselines.py
├── train_logistic_regression.py
├── train_gradient_boosting.py
├── train_random_forest.py
├── train_xgboost.py
├── save_final_model.py
├── inspect_data.py
├── validate_data.py
└── requirements.txt
```

### Analytical notebooks

| Notebook | Purpose |
|---|---|
| 01 | Exploratory data analysis |
| 02 | Feature analysis and engineering |
| 03 | Additional model comparison |
| 04 | Probability calibration |
| 05 | Operational evaluation |
| 06 | Error analysis and robustness |
| 07 | Statistical uncertainty |
| 08 | Final held-out test evaluation |

An additional verification notebook records the
numerical equivalence checks performed when centralizing
the final model pipeline.

## 9. Reproducing the project

### 9.1 Environment

The project was developed using Python 3.12.10 on Windows.

From the repository root, create and activate a virtual
environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Dependency versions are recorded in `requirements.txt`.

### 9.2 Acquire source data

Download the original Olist dataset from Kaggle and
extract the following files into `data/raw/`:

```text
olist_customers_dataset.csv
olist_geolocation_dataset.csv
olist_orders_dataset.csv
olist_order_items_dataset.csv
olist_order_payments_dataset.csv
olist_order_reviews_dataset.csv
olist_products_dataset.csv
olist_sellers_dataset.csv
product_category_name_translation.csv
```

### 9.3 Generate the analytical dataset

From the repository root, execute:

```powershell
python -c "from pathlib import Path; import duckdb; Path('data/processed').mkdir(parents=True, exist_ok=True); con = duckdb.connect(); con.execute(Path('sql/07_validate_export_eda_orders.sql').read_text(encoding='utf-8')); con.close()"
```

The SQL script constructs the order-level dataset,
performs essential validation checks and exports:

```text
data/processed/eda_orders.parquet
```

Expected dataset size: 96,470 orders, including
6,534 late deliveries.

SQL scripts 01-06 document the preceding validation
and dataset development workflow.

Scripts 08-09 provide additional analytical dataset
and temporal partition diagnostics.

Execute SQL scripts from the repository root.

### 9.4 Reproduce the analytical workflow

Run the Python scripts from the repository root.

Open the analytical notebooks in VS Code or a compatible
Jupyter environment, using the project virtual environment
as the kernel and `notebooks/` as the notebook working
directory.

Execute the notebooks in numerical order to reproduce
the analytical workflow.

The historical training scripts preserve earlier model
configurations. The final model configuration is defined
by `build_final_model()` in `train_logistic_regression.py`.

### 9.5 Generate the fitted model artifact

```powershell
python save_final_model.py
```

This fits the frozen final configuration using training
data only and saves:

```text
models/final_logistic_regression.joblib
```

The script verifies exact prediction equivalence before
and after serialization across the validation partition.

The generated artifact is excluded from version control.

Only load joblib artifacts from trusted sources.

### 9.6 Run automated tests

```powershell
python -m pytest tests -v
```

Five automated tests cover freight-share calculation,
missing values, unseen categories, pipeline independence,
evaluation metric correctness and serialization.

All five tests passed in the development environment.

## 10. Technical competencies

The project demonstrates:

- SQL-based relational data processing and validation.
- Python data analysis using pandas and NumPy.
- Feature engineering and scikit-learn pipelines.
- Comparative machine learning evaluation.
- Chronological validation and leakage assessment.
- Probability calibration and operational evaluation.
- Subgroup analysis and temporal robustness assessment.
- Bootstrap uncertainty estimation.
- Model serialization and automated testing.
- Git-based development and reproducibility documentation.

## 11. Project status

Version 1 contains the completed retrospective analytical
study, reusable model pipeline, serialization procedure
and automated correctness tests.

Potential future work includes stronger temporal
validation, prospective evaluation, point-in-time feature
availability assessment and a technical inference
demonstration.

No live deployment or production monitoring system is
included in Version 1.

## 12. Data attribution

Source: Brazilian E-Commerce Public Dataset by Olist.

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The source dataset is distributed under the Creative
Commons Attribution-NonCommercial-ShareAlike 4.0
International licence.

https://creativecommons.org/licenses/by-nc-sa/4.0/

Historical repository commits contain a processed
dataset derived from the original Olist data. Derived
dataset contents remain subject to the applicable
source-data licence conditions.

Raw datasets, regenerated processed datasets and fitted
model artifacts are excluded from the current tracked
repository contents.