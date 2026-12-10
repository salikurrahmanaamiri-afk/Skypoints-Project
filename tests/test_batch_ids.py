from src.batch_ids import generate_batch_id


def test_member_and_redemption_batches_are_separate(tmp_path):
    for name, content in {
        "AUS.xlsx": b"aus", "USA.xlsx": b"usa", "IND.xlsx": b"ind",
        "redemptions_sample.json": b'{"feed_date":"20240115"}',
    }.items():
        (tmp_path / name).write_bytes(content)

    member_batch = generate_batch_id(tmp_path, ["AUS.xlsx", "USA.xlsx", "IND.xlsx"])
    redemption_batch = generate_batch_id(tmp_path, ["redemptions_sample.json"])
    assert member_batch != redemption_batch


def test_batch_ids_are_deterministic(tmp_path):
    for name, content in {"AUS.xlsx": b"aus", "USA.xlsx": b"usa", "IND.xlsx": b"ind"}.items():
        (tmp_path / name).write_bytes(content)

    filenames = ["AUS.xlsx", "USA.xlsx", "IND.xlsx"]
    assert generate_batch_id(tmp_path, filenames) == generate_batch_id(tmp_path, filenames)
