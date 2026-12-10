import json
import uuid

import pandas as pd

from src.snowflake_connection import get_snowflake_connection
from datetime import date, datetime


def clean_value(value):
    """Convert Pandas, NumPy and Python values into JSON-safe values."""

    if value is None or pd.isna(value):
        return None

    if isinstance(value, (pd.Timestamp,datetime, date)):
        return value.isoformat()

    if hasattr(value, "item"):
        return value.item()

    return value


def serialize_record(record):
    return json.dumps({
        key: clean_value(value)
        for key, value in record.items()
    })


def load_raw_records(cursor, raw_df):

    sql = """
        INSERT INTO SKYPOINTS_DB.RAW.RAW_MEMBERS
        (RAW_RECORD, SOURCE_COUNTRY, SOURCE_FILE,
         SOURCE_ROW_NUMBER, BATCH_ID)
        VALUES (%s, %s, %s, %s, %s)
    """

    records = []

    for _, row in raw_df.iterrows():
        records.append((
            serialize_record(row.to_dict()),
            row["SOURCE_COUNTRY"],
            row["SOURCE_FILE"],
            int(row["SOURCE_ROW_NUMBER"]),
            row["BATCH_ID"]
        ))

    if records:
        cursor.executemany(sql, records)


def load_staging_records(cursor, valid_df):
    sql = """
        INSERT INTO SKYPOINTS_DB.STAGING.STG_MEMBERS
        (MEMBER_ID, SOURCE_MEMBER_ID, SOURCE_MEMBER_KEY, MEMBER_NAME,
         ENROLLMENT_DATE, FLIGHT_DATE, TIER_CODE, DOB, MEMBER_TYPE,
         SOURCE_COUNTRY, SOURCE_FILE, BATCH_ID)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    records = []

    for _, row in valid_df.iterrows():
        source_member_id = clean_value(row["SOURCE_MEMBER_ID"])

        records.append((
            clean_value(row["MEMBER_ID"]),
            str(source_member_id) if source_member_id is not None else None,
            clean_value(row["SOURCE_MEMBER_KEY"]),
            clean_value(row["MEMBER_NAME"]),
            clean_value(row["ENROLLMENT_DATE"]),
            clean_value(row["FLIGHT_DATE"]),
            clean_value(row["TIER_CODE"]),
            clean_value(row["DOB"]),
            clean_value(row["MEMBER_TYPE"]),
            clean_value(row["SOURCE_COUNTRY"]),
            clean_value(row["SOURCE_FILE"]),
            clean_value(row["BATCH_ID"])
        ))

    if records:
        cursor.executemany(sql, records)



def load_rejected_records(cursor, rejected_df):
    sql = """
        INSERT INTO SKYPOINTS_DB.RAW.REJECTED_RECORDS_V2
        (REJECTION_ID, SOURCE_COUNTRY, SOURCE_FILE, SOURCE_ROW_NUMBER,
         SOURCE_MEMBER_ID, RAW_RECORD, ERROR_CODE, REJECTION_REASON, BATCH_ID)
        SELECT %s, %s, %s, %s, %s, PARSE_JSON(%s), %s, %s, %s
    """

    for _, row in rejected_df.iterrows():
        record = (
            str(uuid.uuid4()),
            clean_value(row["SOURCE_COUNTRY"]),
            clean_value(row["SOURCE_FILE"]),
            int(row["SOURCE_ROW_NUMBER"]),
            str(clean_value(row["SOURCE_MEMBER_ID"])),
            serialize_record(row.to_dict()),
            clean_value(row["ERROR_CODE"]),
            clean_value(row["REJECTION_REASON"]),
            clean_value(row["BATCH_ID"])
        )

        cursor.execute(sql, record)



def load_member_data(raw_df, valid_df, rejected_df):

    batch_ids = set(raw_df["BATCH_ID"].dropna().unique())

    if len(batch_ids) != 1:
        raise ValueError("Expected exactly one batch ID.")

    batch_id = next(iter(batch_ids))

    connection = None
    cursor = None

    try:
        connection = get_snowflake_connection()
        cursor = connection.cursor()

        # Prevent loading the same batch twice
        cursor.execute(
            """
                SELECT COUNT(*)
                FROM SKYPOINTS_DB.RAW.RAW_MEMBERS
                WHERE BATCH_ID = %s
            """,
            (batch_id,)
        )

        if cursor.fetchone()[0] > 0:
            raise ValueError(
                f"Batch already loaded: {batch_id}"
            )

        load_raw_records(cursor, raw_df)
        load_staging_records(cursor, valid_df)
        load_rejected_records(cursor, rejected_df)

        connection.commit()

        return {
            "batch_id": batch_id,
            "raw_records": len(raw_df),
            "valid_records": len(valid_df),
            "rejected_records": len(rejected_df)
        }

    except Exception:
        if connection:
            connection.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
