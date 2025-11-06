This repository includes `merge_csvs.py`, a small utility to merge all CSV files found in `team_data_2024_csvs/team_data` into `team_data_2024_csvs/merged_2024.csv` and remove exact duplicate rows.

How to run:

```bash
python3 merge_csvs.py
```

What it does:
- Reads all `*.csv` in `team_data_2024_csvs/team_data` (skips files without headers).
- Builds a union of columns, preserving the order from the first file seen and appending new columns.
- Considers rows duplicates when all column values (after stripping whitespace) match.
- Writes `team_data_2024_csvs/merged_2024.csv` with deduplicated rows.

Notes:
- If you want a different duplicate rule (for example by player name or a specific key), edit `merge_csvs.py` accordingly.
