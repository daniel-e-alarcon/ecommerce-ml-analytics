
from pathlib import Path
import duckdb
import json

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data" / "raw"
REPORT_PATH = PROJECT_DIR / "reports" / "data_quality.json"

# Candidate keys from the Olist schema (not yet verified)
TABLE_KEYS = {
    "olist_orders_dataset": ["order_id"],
    "olist_customers_dataset": ["customer_id"],
    "olist_order_items_dataset": ["order_id", "order_item_id"],
    "olist_order_payments_dataset": ["order_id", "payment_sequential"],
    "olist_order_reviews_dataset": ["review_id"],
    "olist_products_dataset": ["product_id"],
    "olist_sellers_dataset": ["seller_id"],
    "product_category_name_translation": ["product_category_name"],
    # Geolocation ZIP prefixes are not unique identifiers.
    "olist_geolocation_dataset": None,
}

# Basic domain constraints that can be checked now
NONNEGATIVE_COLUMNS = {
    "olist_order_items_dataset": ["price", "freight_value"],
    "olist_order_payments_dataset": ["payment_value", "payment_installments"],
    "olist_products_dataset": [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
}

def quote_identifier(name):
    return '"' + name.replace('"', '""') + '"'

con = duckdb.connect()

files = sorted(DATA_DIR.glob("*.csv"))

if not files:
    raise FileNotFoundError(f"No CSV files found in {DATA_DIR}")

found_tables = {file.stem for file in files}
expected_tables = set(TABLE_KEYS)

if found_tables != expected_tables:
    raise ValueError(
        f"Missing tables: {sorted(expected_tables - found_tables)}; "
        f"Unexpected tables: {sorted(found_tables - expected_tables)}"
    )

report = {}

try:
    for file in files:
        table = file.stem
        print(f"\nValidating: {table}")

        # Escape single quotes in the file path for SQL
        path = file.as_posix().replace("'", "''")
        source = f"read_csv_auto('{path}')"

        # Schema
        schema = con.execute(
            f"DESCRIBE SELECT * FROM {source}"
        ).fetchall()

        columns = [row[0] for row in schema]
        column_types = {row[0]: row[1] for row in schema}

        # Row count and missingness
        expressions = ["COUNT(*) AS total_rows"]

        for col in columns:
            quoted = quote_identifier(col)
            expressions.append(
                f"COUNT(*) FILTER (WHERE {quoted} IS NULL)"
            )

        results = con.execute(
            f"SELECT {', '.join(expressions)} FROM {source}"
        ).fetchone()

        total_rows = results[0]

        missing_values = {}

        for col, count in zip(columns, results[1:]):
            missing_values[col] = {
                "count": count,
                "percentage": round(
                    100 * count / total_rows, 2
                ) if total_rows else 0
            }

        # Exact duplicate rows (additional copies)
        distinct_rows = con.execute(
            f"SELECT COUNT(*) FROM "
            f"(SELECT DISTINCT * FROM {source})"
        ).fetchone()[0]

        duplicate_rows = total_rows - distinct_rows

        # Candidate-key validation
        key_columns = TABLE_KEYS[table]
        key_validation = None

        if key_columns:
            quoted_keys = [
                quote_identifier(col) for col in key_columns
            ]

            key_list = ", ".join(quoted_keys)
            null_condition = " OR ".join(
                f"{col} IS NULL" for col in quoted_keys
            )

            null_key_rows = con.execute(
                f"SELECT COUNT(*) FROM {source} "
                f"WHERE {null_condition}"
            ).fetchone()[0]

            distinct_keys = con.execute(
                f"SELECT COUNT(*) FROM "
                f"(SELECT DISTINCT {key_list} FROM {source})"
            ).fetchone()[0]

            key_validation = {
                "columns": key_columns,
                "distinct_keys": distinct_keys,
                "duplicate_key_rows": total_rows - distinct_keys,
                "null_key_rows": null_key_rows,
                "is_unique_and_nonnull": (
                    distinct_keys == total_rows
                    and null_key_rows == 0
                )
            }

        # Basic numeric validity
        invalid_values = {}

        for col in NONNEGATIVE_COLUMNS.get(table, []):
            quoted = quote_identifier(col)

            negative_count = con.execute(
                f"SELECT COUNT(*) FROM {source} "
                f"WHERE {quoted} < 0"
            ).fetchone()[0]

            invalid_values[col] = {
                "negative_count": negative_count
            }

        # Review scores should be integers from 1 to 5
        if table == "olist_order_reviews_dataset":
            invalid_score_count = con.execute(
                f"SELECT COUNT(*) FROM {source} "
                f"WHERE review_score NOT BETWEEN 1 AND 5"
            ).fetchone()[0]

            invalid_values["review_score"] = {
                "outside_1_to_5": invalid_score_count
            }

        # Preserve all calculated validation results
        report[table] = {
            "total_rows": total_rows,
            "total_columns": len(columns),
            "column_types": column_types,
            "missing_values": missing_values,
            "duplicate_rows": duplicate_rows,
            "candidate_key": key_validation,
            "invalid_values": invalid_values
        }

        print(f"  Rows: {total_rows}")
        print(f"  Columns: {len(columns)}")
        print(f"  Exact duplicate rows: {duplicate_rows}")
        print(f"  Candidate key: {key_validation}")
        print(f"  Invalid values: {invalid_values}")

    # Save only after all nine tables have been processed
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"\nValidation report saved to: {REPORT_PATH}")

finally:
    con.close()
