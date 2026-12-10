from pathlib import Path
from run_pipeline import generate_batch_id

INPUT_DIR = Path("data/raw")


def test_member_and_redemption_batches_are_separate():
    member_batch = generate_batch_id(
        INPUT_DIR,
        ["AUS.xlsx", "USA.xlsx", "IND.xlsx"]
    )

    redemption_batch = generate_batch_id(
        INPUT_DIR,
        ["redemptions_sample.json"]
    )

    assert member_batch != redemption_batch


def test_batch_ids_are_deterministic():
    first = generate_batch_id(
        INPUT_DIR,
        ["AUS.xlsx", "USA.xlsx", "IND.xlsx"]
    )

    second = generate_batch_id(
        INPUT_DIR,
        ["AUS.xlsx", "USA.xlsx", "IND.xlsx"]
    )

    assert first == second
