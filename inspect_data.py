
from pathlib import Path
import csv

DATA_DIR = Path(__file__).resolve().parent / "data" / "raw"

for filename in ["session_raw.csv", "events_raw.csv"]:
    path = DATA_DIR / filename

    print(f"\n{'=' * 60}")
    print(f"FILE: {filename}")
    print(f"Size: {path.stat().st_size / (1024**2):.1f} MB")

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        columns = next(reader)

        print(f"Columns: {len(columns)}")
        print("Column names:", columns)

        print("\nFirst 3 rows:")
        for _, row in zip(range(3), reader):
            print(row)

        print("\nCounting records...")
        count = sum(1 for _ in reader) + 3
        print(f"Data rows: {count:,}")
