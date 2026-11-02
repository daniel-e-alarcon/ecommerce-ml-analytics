### Data quality validation (2026-11-02)

Automated validation completed across all nine Olist CSV files using `validate_data.py`. Results saved in `reports/data_quality.json`.

Checks included inferred data types, row counts, missingness, exact duplicate rows, candidate-key uniqueness and nulls, and selected numeric validity constraints.

**Findings:** The geolocation table contains 261,831 duplicate-row occurrences. The reviews table has 814 repeated `review_id` occurrences beyond the number of distinct IDs, so `review_id` is not unique. Other candidate keys passed. No violations were found in the implemented numeric checks.

Missing delivery timestamps and product attributes require consideration during target and predictor feasibility assessment.

**Outstanding:** Investigate duplicate implications for joins, validate relational and temporal consistency, and assess prediction feasibility. No records have been modified or excluded.

