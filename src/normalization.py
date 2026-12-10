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


def parse_date(value, country):
    if pd.isna(value):
        return pd.NaT

    if country == "USA":
        date_string = "".join(
            char for char in str(value)
            if char.isdigit()
        ).zfill(8)

        return pd.to_datetime(
            date_string,
            format="%m%d%Y",
            errors="coerce"
        )

    return pd.to_datetime(value, errors="coerce")


def normalize_member_data(raw_df: pd.DataFrame):

    normalized_dfs = []

    standard_columns = [
        "SOURCE_MEMBER_ID",
        "MEMBER_NAME",
        "TIER_CODE",
        "DOB",
        "ENROLLMENT_DATE",
        "FLIGHT_DATE",
        "MEMBER_TYPE",
    ]

    metadata_columns = [
        "SOURCE_COUNTRY",
        "SOURCE_FILE",
        "SOURCE_ROW_NUMBER",
    ]

    for country, column_mapping in COUNTRY_COLUMN_MAP.items():

        country_df = raw_df[
            raw_df["SOURCE_COUNTRY"] == country
        ].copy()

        required_columns = (
            list(column_mapping.keys()) + metadata_columns
        )

        country_df = country_df[required_columns]

        country_df = country_df.rename(
            columns=column_mapping
        )

        for column in standard_columns:
            if column not in country_df.columns:
                country_df[column] = pd.NA

        for column in ["DOB", "ENROLLMENT_DATE", "FLIGHT_DATE"]:
            country_df[column] = country_df[column].apply(
                lambda value: parse_date(value, country)
            )

        country_df = country_df[
            standard_columns + metadata_columns
        ]

        normalized_dfs.append(country_df)

    normalized_df = pd.concat(
        normalized_dfs,
        ignore_index=True
    )

    # Generate country-scoped member identifiers
    normalized_df["MEMBER_ID"] = (
        normalized_df["SOURCE_COUNTRY"].astype(str)
        + ":"
        + normalized_df["SOURCE_MEMBER_ID"].astype(str)
    )

    normalized_df["SOURCE_MEMBER_KEY"] = (
        normalized_df["MEMBER_ID"]
    )

    # Validate each record
    valid_records = []
    rejected_records = []

    for _, row in normalized_df.iterrows():

        errors = []

        if pd.isna(row["SOURCE_MEMBER_ID"]):
            errors.append("MISSING_MEMBER_ID")

        if pd.isna(row["MEMBER_NAME"]) or not str(row["MEMBER_NAME"]).strip():
            errors.append("MISSING_MEMBER_NAME")

        if pd.isna(row["ENROLLMENT_DATE"]):
            errors.append("INVALID_OR_MISSING_ENROLLMENT_DATE")

        record = row.to_dict()

        if errors:
            record["ERROR_CODE"] = "DATA_VALIDATION_FAILED"
            record["REJECTION_REASON"] = "; ".join(errors)
            rejected_records.append(record)
        else:
            valid_records.append(record)

    valid_df = pd.DataFrame(valid_records)
    rejected_df = pd.DataFrame(rejected_records)

    return valid_df, rejected_df
