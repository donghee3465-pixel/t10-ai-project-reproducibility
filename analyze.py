"""Recalculate the study's paired counts from the recorded observations."""
import argparse
import csv
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file", nargs="?", type=Path,
                        default=Path(__file__).parent / "observations" / "observations.csv")
    args = parser.parse_args()
    with args.csv_file.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 6 or len({row["case"] for row in rows}) != 6:
        raise ValueError("Expected six distinct project cases.")
    before = sum(int(row["condition_a"]) for row in rows)
    after = sum(int(row["condition_b"]) for row in rows)
    print(f"A: {before}/{len(rows)} ({before / len(rows):.1%})")
    print(f"B: {after}/{len(rows)} ({after / len(rows):.1%})")
    print(f"B - A: {(after - before) / len(rows) * 100:.1f} percentage points")
    print("H1:", "supported" if after * 2 >= len(rows) else "not supported")
    for row in rows:
        print(f"{row['case']}: {row['passed']}/{row['total']}" if row["total"] else
              f"{row['case']}: no qualifying execution recorded")

if __name__ == "__main__":
    main()
