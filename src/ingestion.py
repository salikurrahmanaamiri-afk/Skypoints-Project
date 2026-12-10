"""Read country-specific Excel files and attach source metadata."""

from pathlib import Path

import pandas as pd

COUNTRY_FILES = {
    "AUS": "AUS.xlsx",
    "USA": "USA.xlsx",
    "IND": "IND.xlsx",
}


def load_member_file(file_path: str | Path, source_country: str) -> pd.DataFrame:
    """Load one Excel file while retaining its source columns and values."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Source file not found: {path}")

    df = pd.read_excel(path, dtype=object, engine="openpyxl")
    df.columns = df.columns.astype(str).str.strip()
    df["SOURCE_COUNTRY"] = source_country
    df["SOURCE_FILE"] = path.name
    df["SOURCE_ROW_NUMBER"] = range(1, len(df) + 1)
    return df


def load_all_member_files(input_dir: str | Path) -> pd.DataFrame:
    """Load and combine the configured country files in a stable order."""
    directory = Path(input_dir)
    frames = [
        load_member_file(directory / filename, country)
        for country, filename in COUNTRY_FILES.items()
    ]
    return pd.concat(frames, ignore_index=True, sort=False)
