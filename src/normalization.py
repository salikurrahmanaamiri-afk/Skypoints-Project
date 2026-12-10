"""Map country-specific member records to a common schema and validate them."""

import pandas as pd

COUNTRY_COLUMN_MAP = {
    "AUS": {
        "Unique ID": "SOURCE_MEMBER_ID",
        "Member Name": "MEMBER_NAME",
        "Tier Type": "TIER_CODE",
        "Date of Birth": "DOB",
        "Date of Enrollment": "ENROLLMENT_DATE",
        "Date of Flight": "FLIGHT_DATE",
    },
    "USA": {
        "ID": "SOURCE_MEMBER_ID",
        "Name": "MEMBER_NAME",
        "TierCode": "TIER_CODE",
        "EnrollmentDate": "ENROLLMENT_DATE",
        "FlightDate": "FLIGHT_DATE",
    },
    "IND": {
        "ID": "SOURCE_MEMBER_ID",
        "Name": "MEMBER_NAME",
        "DOB": "DOB",
        "TierCode": "TIER_CODE",
        "EnrollmentDate": "ENROLLMENT_DATE",
        "Flight Date": "FLIGHT_DATE",
        "Individual or Corporate": "MEMBER_TYPE",
    },
}

OPTIONAL_COLUMN_MAP = {
    "Agent Name": "AGENT_NAME",
    "Agent_Name": "AGENT_NAME",
    "State": "STATE",
    "Country": "COUNTRY_CODE",
    "Post Code": "POST_CODE",
    "Post_Code": "POST_CODE",
    "Active Member": "IS_ACTIVE",
    "FLAG": "IS_ACTIVE",
}

STANDARD_COLUMNS = [
    "SOURCE_MEMBER_ID", "MEMBER_NAME", "TIER_CODE", "DOB",
    "ENROLLMENT_DATE", "FLIGHT_DATE", "AGENT_NAME", "STATE",
    "COUNTRY_CODE", "POST_CODE", "IS_ACTIVE", "MEMBER_TYPE",
]
METADATA_COLUMNS = ["SOURCE_COUNTRY", "SOURCE_FILE", "SOURCE_ROW_NUMBER"]


def parse_date(value, country: str):
    """Parse a source date; USA numeric dates use MMDDYYYY convention."""
    if pd.isna(value):
        return pd.NaT

    if country == "USA":
        digits = "".join(char for char in str(value) if char.isdigit())
        if not digits or len(digits) > 8:
            return pd.NaT
        date_string = digits.zfill(8)
        return pd.to_datetime(date_string, format="%m%d%Y", errors="coerce")

    return pd.to_datetime(value, errors="coerce")


def normalize_member_data(raw_df: pd.DataFrame):
    """Return (valid_records, rejected_records) using the agreed business rules."""
    required_metadata = set(METADATA_COLUMNS)
    missing_metadata = required_metadata.difference(raw_df.columns)
    if missing_metadata:
        raise ValueError(f"Missing ingestion metadata columns: {sorted(missing_metadata)}")

    normalized_frames = []
    for country, country_mapping in COUNTRY_COLUMN_MAP.items():
        country_df = raw_df.loc[raw_df["SOURCE_COUNTRY"] == country].copy()
        if country_df.empty:
            continue

        available_optional = {
            source: target
            for source, target in OPTIONAL_COLUMN_MAP.items()
            if source in country_df.columns
        }
        mapping = {**country_mapping, **available_optional}
        selected = [column for column in mapping if column in country_df.columns]
        selected += METADATA_COLUMNS
        country_df = country_df[selected].rename(columns=mapping)

        for column in STANDARD_COLUMNS:
            if column not in country_df.columns:
                country_df[column] = pd.NA

        country_df["COUNTRY_CODE"] = country_df["COUNTRY_CODE"].fillna(country)
        for column in ("DOB", "ENROLLMENT_DATE", "FLIGHT_DATE"):
            country_df[column] = country_df[column].apply(
                lambda value: parse_date(value, country)
            )

        normalized_frames.append(country_df[STANDARD_COLUMNS + METADATA_COLUMNS])

    if not normalized_frames:
        empty_columns = STANDARD_COLUMNS + METADATA_COLUMNS + ["MEMBER_ID", "SOURCE_MEMBER_KEY"]
        return pd.DataFrame(columns=empty_columns), pd.DataFrame(
            columns=empty_columns + ["ERROR_CODE", "REJECTION_REASON"]
        )

    normalized = pd.concat(normalized_frames, ignore_index=True)
    normalized["MEMBER_ID"] = (
        normalized["SOURCE_COUNTRY"].astype(str)
        + ":"
        + normalized["SOURCE_MEMBER_ID"].astype("string").fillna("")
    )
    normalized["SOURCE_MEMBER_KEY"] = normalized["MEMBER_ID"]

    valid_rows, rejected_rows = [], []
    for row in normalized.to_dict(orient="records"):
        errors = []
        source_id = row["SOURCE_MEMBER_ID"]
        member_name = row["MEMBER_NAME"]

        if pd.isna(source_id) or not str(source_id).strip():
            errors.append("MISSING_MEMBER_ID")
        if pd.isna(member_name) or not str(member_name).strip():
            errors.append("MISSING_MEMBER_NAME")
        if pd.isna(row["ENROLLMENT_DATE"]):
            errors.append("INVALID_OR_MISSING_ENROLLMENT_DATE")

        if errors:
            row["ERROR_CODE"] = "DATA_VALIDATION_FAILED"
            row["REJECTION_REASON"] = "; ".join(errors)
            rejected_rows.append(row)
        else:
            valid_rows.append(row)

    return pd.DataFrame(valid_rows), pd.DataFrame(rejected_rows)
