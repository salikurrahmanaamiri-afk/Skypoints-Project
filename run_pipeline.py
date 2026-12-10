"""Run member and redemption ingestion batches."""

from pathlib import Path

from src.batch_ids import generate_batch_id
from src.ingestion import load_all_member_files
from src.normalization import normalize_member_data
from src.snowflake_loader import load_member_data, load_redemption_data

INPUT_DIR = Path("data/raw")


def main():
    member_batch_id = generate_batch_id(
        INPUT_DIR, ["AUS.xlsx", "USA.xlsx", "IND.xlsx"]
    )
    redemption_batch_id = generate_batch_id(
        INPUT_DIR, ["redemptions_sample.json"]
    )

    raw_df = load_all_member_files(INPUT_DIR)
    raw_df["BATCH_ID"] = member_batch_id
    valid_df, rejected_df = normalize_member_data(raw_df)
    valid_df["BATCH_ID"] = member_batch_id
    rejected_df["BATCH_ID"] = member_batch_id

    print("\nStarting member pipeline...")
    print("Member pipeline:", load_member_data(raw_df, valid_df, rejected_df))

    print("\nStarting redemption pipeline...")
    print("Redemption pipeline:", load_redemption_data(
        INPUT_DIR / "redemptions_sample.json", redemption_batch_id
    ))


if __name__ == "__main__":
    main()
