from pathlib import Path
import hashlib

from src.ingestion import load_all_member_files
from src.normalization import normalize_member_data
from src.snowflake_loader import load_member_data

INPUT_DIR = Path("data/raw")


def generate_batch_id(input_dir):

    digest = hashlib.sha256()

    for filename in ("AUS.xlsx", "USA.xlsx", "IND.xlsx"):
        digest.update((input_dir / filename).read_bytes())

    return digest.hexdigest()[:32]


def main():

    batch_id = generate_batch_id(INPUT_DIR)

    raw_df = load_all_member_files(INPUT_DIR)
    raw_df["BATCH_ID"] = batch_id

    valid_df, rejected_df = normalize_member_data(raw_df)

    valid_df["BATCH_ID"] = batch_id
    rejected_df["BATCH_ID"] = batch_id

    print("\nStarting member pipeline...")

    results = load_member_data(
        raw_df,
        valid_df,
        rejected_df
    )

    print("\nSnowflake loading successful!")
    print(results)


if __name__ == "__main__":
    main()
