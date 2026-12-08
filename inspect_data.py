from pathlib import Path
import pandas as pd
import json

# Locate the raw data folder
DATA_DIR = Path("data/raw")

# Read Excel files
for file in DATA_DIR.glob("*.xlsx"):
    df = pd.read_excel(file)

    print(f"\n{'=' * 50}")
    print(f"FILE: {file.name}")
    print(f"SHAPE: {df.shape}")
    print("\nCOLUMNS:")
    print(df.columns.tolist())
    print("\nDATA:")
    print(df.to_string(index=False))

# Read redemption JSON
json_file = DATA_DIR / "redemptions_sample.json"

with open(json_file, "r", encoding="utf-8") as f:
    redemption_data = json.load(f)

print(f"\n{'=' * 50}")
print("FILE: redemptions_sample.json")
print(json.dumps(redemption_data, indent=4))
