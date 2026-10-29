from pathlib import Path
from datetime import datetime, timezone
import csv
import json

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data" / "raw"
REPORT_PATH = PROJECT_DIR / "reports" / "raw_manifest.json"

# Automatically discover CSV files
files = sorted(DATA_DIR.glob("*.csv"))

if not files:
    raise FileNotFoundError(f"No CSV files found in {DATA_DIR}")

manifest = {
    "inspection_timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "files": {}
}

for path in files:
    filename = path.name
    size_bytes = path.stat().st_size

    print(f"\n{'=' * 60}")
    print(f"FILE: {filename}")
    print(f"Size: {size_bytes / (1024**2):.1f} MiB")

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        columns = next(reader)

        print(f"Columns: {len(columns)}")
        print("Column names:", columns)

        print("\nFirst 3 rows:")
        sample_rows = []

        for _, row in zip(range(3), reader):
            print(row)
            sample_rows.append(row)

        print("\nCounting records...")
        count = len(sample_rows) + sum(1 for _ in reader)
        print(f"Data rows: {count:,}")

    manifest["files"][filename] = {
        "size_bytes": size_bytes,
        "row_count": count,
        "column_count": len(columns),
        "columns": columns
    }

REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

with REPORT_PATH.open("w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print(f"\nInspected {len(files)} CSV files.")
print(f"Manifest saved to: {REPORT_PATH}")