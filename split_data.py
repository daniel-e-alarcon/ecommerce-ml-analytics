from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "eda_orders.parquet"


def load_partitions():
    """Load orders and partition them chronologically by purchase date."""
    df = pd.read_parquet(DATA_PATH)
    date = df["order_purchase_timestamp"]

    train = df[(date >= "2017-01-01") & (date < "2018-04-01")]
    validation = df[(date >= "2018-05-01") & (date < "2018-07-01")]
    test = df[(date >= "2018-07-01") & (date < "2018-09-01")]

    return train, validation, test


def verify_partitions(train, validation, test):
    """Check partition sizes, dates, order IDs, and target completeness."""
    partitions = {
        "Training": (train, "2017-01-01", "2018-04-01", 64053),
        "Validation": (validation, "2018-05-01", "2018-07-01", 12845),
        "Test": (test, "2018-07-01", "2018-09-01", 12507),
    }

    for name, (partition, start, end, expected_count) in partitions.items():
        dates = partition["order_purchase_timestamp"]

        assert len(partition) == expected_count, f"{name}: unexpected row count"
        assert dates.notna().all(), f"{name}: missing purchase dates"
        assert dates.ge(start).all(), f"{name}: dates before start"
        assert dates.lt(end).all(), f"{name}: dates after end"
        assert partition["order_id"].is_unique, f"{name}: duplicate order IDs"
        assert partition["late_delivery"].notna().all(), f"{name}: missing targets"

    train_ids = set(train["order_id"])
    validation_ids = set(validation["order_id"])
    test_ids = set(test["order_id"])

    assert train_ids.isdisjoint(validation_ids)
    assert train_ids.isdisjoint(test_ids)
    assert validation_ids.isdisjoint(test_ids)

    print("All partition integrity checks passed.")

    for name, (partition, _, _, _) in partitions.items():
        print(
            f"{name}: {len(partition):,} orders, "
            f"{partition['late_delivery'].mean():.2%} late"
        )

        missing = partition.isna().sum()
        missing = missing[missing > 0]
        print(f"Missing values:\n{missing.to_string() if not missing.empty else 'None'}")


if __name__ == "__main__":
    train, validation, test = load_partitions()
    verify_partitions(train, validation, test)
