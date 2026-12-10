"""Print a local preview of the raw Excel and JSON input files."""

import json
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/raw")


def main():
    if not DATA_DIR.is_dir():
        raise FileNotFoundError(f"Input folder not found: {DATA_DIR}")

    for file_path in sorted(DATA_DIR.glob("*.xlsx")):
        df = pd.read_excel(file_path, dtype=object, engine="openpyxl")
        print(f"\n{'=' * 50}\nFILE: {file_path.name}\nSHAPE: {df.shape}")
        print("COLUMNS:", df.columns.tolist())
        print(df.to_string(index=False))

    json_path = DATA_DIR / "redemptions_sample.json"
    if json_path.is_file():
        payload = json.loads(json_path.read_text(encoding="utf-8"))
        print(f"\n{'=' * 50}\nFILE: {json_path.name}")
        print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
