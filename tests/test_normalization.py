from src.normalization import normalize_member_data, parse_date


def test_valid_and_rejected_record_counts(raw_member_df):
    valid_df, rejected_df = normalize_member_data(raw_member_df)
    assert len(valid_df) == 8
    assert len(rejected_df) == 1


def test_invalid_enrollment_date_is_rejected(raw_member_df):
    _, rejected_df = normalize_member_data(raw_member_df)
    assert "Jonnathan" in rejected_df["MEMBER_NAME"].values


def test_usa_date_parsing():
    result = parse_date(1052022, "USA")
    assert result.strftime("%Y-%m-%d") == "2022-01-05"
