from src.ingestion import load_all_member_files


def test_load_all_member_files():
    df = load_all_member_files("data/raw")

    assert len(df) == 9


def test_all_countries_are_loaded():
    df = load_all_member_files("data/raw")

    assert set(df["SOURCE_COUNTRY"]) == {
        "AUS", "USA", "IND"
    }


def test_source_metadata_exists():
    df = load_all_member_files("data/raw")

    assert "SOURCE_FILE" in df.columns
    assert "SOURCE_ROW_NUMBER" in df.columns
