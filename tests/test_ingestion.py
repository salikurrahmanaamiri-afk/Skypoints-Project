import pandas as pd

from src.ingestion import load_all_member_files, load_member_file


def _write_source_files(folder):
    samples = {
        "AUS.xlsx": pd.DataFrame({"Unique ID": [1, 2, 3], "Member Name": ["A", "B", "C"]}),
        "USA.xlsx": pd.DataFrame({"ID": [1, 2, 3], "Name": ["D", "E", "F"]}),
        "IND.xlsx": pd.DataFrame({"ID": [1, 2, 3], "Name": ["G", "H", "I"]}),
    }
    for filename, frame in samples.items():
        frame.to_excel(folder / filename, index=False)


def test_load_all_member_files(tmp_path):
    _write_source_files(tmp_path)
    df = load_all_member_files(tmp_path)
    assert len(df) == 9


def test_all_countries_are_loaded(tmp_path):
    _write_source_files(tmp_path)
    df = load_all_member_files(tmp_path)
    assert set(df["SOURCE_COUNTRY"]) == {"AUS", "USA", "IND"}


def test_source_metadata_exists(tmp_path):
    _write_source_files(tmp_path)
    df = load_member_file(tmp_path / "AUS.xlsx", "AUS")
    assert "SOURCE_FILE" in df.columns
    assert "SOURCE_ROW_NUMBER" in df.columns
    assert df["SOURCE_ROW_NUMBER"].tolist() == [1, 2, 3]
