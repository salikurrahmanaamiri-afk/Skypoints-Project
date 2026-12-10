from pathlib import Path
import hashlib

from src.ingestion import load_all_member_files
from src.normalization import normalize_member_data
from src.snowflake_loader import (
    load_member_data,
    load_redemption_data
)

INPUT_DIR = Path("data/raw")


def generate_batch_id(input_dir, filenames):
    digest = hashlib.sha256()

    for filename in filenames:
        digest.update((input_dir / filename).read_bytes())

    return digest.hexdigest()[:32]


def main():

    # Generate independent batch IDs
    member_batch_id = generate_batch_id(
        INPUT_DIR,
        ["AUS.xlsx", "USA.xlsx", "IND.xlsx"]
    )

    redemption_batch_id = generate_batch_id(
        INPUT_DIR,
        ["redemptions_sample.json"]
    )

    # MEMBER PIPELINE
    raw_df = load_all_member_files(INPUT_DIR)
    raw_df["BATCH_ID"] = member_batch_id

    valid_df, rejected_df = normalize_member_data(raw_df)

    valid_df["BATCH_ID"] = member_batch_id
    rejected_df["BATCH_ID"] = member_batch_id

    print("\nStarting member pipeline...")

    member_results = load_member_data(
        raw_df,
        valid_df,
        rejected_df
    )

    print("Member pipeline:", member_results)

    # REDEMPTION PIPELINE
    redemption_file = INPUT_DIR / "redemptions_sample.json"

    print("\nStarting redemption pipeline...")

    redemption_results = load_redemption_data(
        redemption_file,
        redemption_batch_id
    )

    print("Redemption pipeline:", redemption_results)


if __name__ == "__main__":
    main()
