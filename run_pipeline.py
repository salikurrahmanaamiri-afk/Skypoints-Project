from pathlib import Path
import hashlib

from src.ingestion import load_all_member_files
from src.normalization import normalize_member_data


INPUT_DIR = Path("data/raw")


def generate_batch_id(input_dir):
    """Generate a repeatable ID based on source file contents."""

    digest = hashlib.sha256()

    for filename in ("AUS.xlsx", "USA.xlsx", "IND.xlsx"):
        file_path = input_dir / filename
        digest.update(file_path.read_bytes())

    return digest.hexdigest()[:32]


def main():

    # 1. Generate batch ID
    batch_id = generate_batch_id(INPUT_DIR)

    # 2. Ingest source files
    raw_df = load_all_member_files(INPUT_DIR)

    # Attach batch ID to raw records
    raw_df["BATCH_ID"] = batch_id

    # 3. Normalize and validate
    valid_df, rejected_df = normalize_member_data(raw_df)

    # Attach the same batch ID to both outputs
    valid_df["BATCH_ID"] = batch_id
    rejected_df["BATCH_ID"] = batch_id

    # 4. Display pipeline results
    print("\n========== SKYPOINTS MEMBER PIPELINE ==========")

    print(f"Batch ID: {batch_id}")
    print(f"Raw records: {len(raw_df)}")
    print(f"Valid records: {len(valid_df)}")
    print(f"Rejected records: {len(rejected_df)}")

    print("\nVALID RECORDS:")
    print(
        valid_df[
            ["MEMBER_ID", "MEMBER_NAME", "SOURCE_COUNTRY"]
        ].to_string(index=False)
    )

    print("\nREJECTED RECORDS:")
    if not rejected_df.empty:
        print(
            rejected_df[
                ["MEMBER_NAME", "REJECTION_REASON"]
            ].to_string(index=False)
        )
    else:
        print("No rejected records.")

    print("\n===============================================")


if __name__ == "__main__":
    main()
