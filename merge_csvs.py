#!/usr/bin/env python3
"""
Merge all CSV files in `team_data_2024_csvs/team_data` into
`team_data_2024_csvs/merged_2024.csv`, removing exact duplicate rows.

Behavior/assumptions:
- Treat duplicate rows as identical values across the final union of columns.
- Preserve column order: columns from the first file seen, then any new columns appended
  in the order they are encountered.
- Empty CSV files are skipped.

Usage: python3 merge_csvs.py
"""
import csv
import glob
import os
import sys

ROOT = os.path.dirname(__file__)
INPUT_DIR = os.path.join(ROOT, "team_data_2024_csvs", "team_data")
OUTPUT_PATH = os.path.join(ROOT, "team_data_2024_csvs", "merged_2024.csv")

def find_csv_files():
    pattern = os.path.join(INPUT_DIR, "*.csv")
    return sorted(glob.glob(pattern))


def main():
    files = find_csv_files()
    if not files:
        print("No CSV files found in:", INPUT_DIR)
        sys.exit(1)

    ordered_fieldnames = []
    all_cols = set()
    loaded_rows = []
    total_input_rows = 0

    for fpath in files:
        try:
            with open(fpath, newline='', encoding='utf-8') as fh:
                reader = csv.DictReader(fh)
                fnames = reader.fieldnames or []
                # skip completely empty files (no header)
                if not fnames:
                    print(f"Skipping empty or header-less file: {os.path.basename(fpath)}")
                    continue
                for col in fnames:
                    if col not in all_cols:
                        all_cols.add(col)
                        ordered_fieldnames.append(col)
                for row in reader:
                    # keep raw row dict; we'll normalize later
                    loaded_rows.append(row)
                    total_input_rows += 1
        except Exception as e:
            print(f"Error reading {fpath}: {e}")

    # Make sure any keys in rows not in ordered_fieldnames are appended
    for r in loaded_rows:
        for col in r.keys():
            if col not in all_cols:
                all_cols.add(col)
                ordered_fieldnames.append(col)

    if not ordered_fieldnames:
        print("No columns discovered across CSVs. Nothing to write.")
        sys.exit(1)

    seen = set()
    deduped_rows = []

    for r in loaded_rows:
        # normalize: strip whitespace from values; guard against None
        def _norm(val):
            if val is None:
                return ''
            return str(val).strip()
        key = tuple((_norm(r.get(col, '')) for col in ordered_fieldnames))
        if key in seen:
            continue
        seen.add(key)
        out_row = {col: _norm(r.get(col, '')) for col in ordered_fieldnames}
        deduped_rows.append(out_row)

    # Write merged file
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    try:
        with open(OUTPUT_PATH, 'w', newline='', encoding='utf-8') as outfh:
            writer = csv.DictWriter(outfh, fieldnames=ordered_fieldnames)
            writer.writeheader()
            for row in deduped_rows:
                writer.writerow(row)
    except Exception as e:
        print(f"Error writing output file: {e}")
        sys.exit(1)

    print("Merge complete.")
    print(f"Input files scanned: {len(files)}")
    print(f"Total input rows (excluding headers): {total_input_rows}")
    print(f"Unique rows written: {len(deduped_rows)}")
    print(f"Output file: {OUTPUT_PATH}")


if __name__ == '__main__':
    main()
