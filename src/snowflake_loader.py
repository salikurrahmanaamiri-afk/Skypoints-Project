"""Transactional Snowflake loaders for member and redemption batches."""

import json
import uuid
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from src.snowflake_connection import get_snowflake_connection


def clean_value(value):
    """Convert Pandas, NumPy and Python scalar values to connector-safe values."""
    if value is None:
        return None
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return None if pd.isna(value) else value.isoformat()
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def serialize_record(record: dict) -> str:
    return json.dumps({key: clean_value(value) for key, value in record.items()})


def load_raw_records(cursor, raw_df: pd.DataFrame) -> None:
    sql = """
        INSERT INTO SKYPOINTS_DB.RAW.RAW_MEMBERS
        (RAW_RECORD, SOURCE_COUNTRY, SOURCE_FILE, SOURCE_ROW_NUMBER, BATCH_ID)
        VALUES (%s, %s, %s, %s, %s)
    """
    records = [
        (
            serialize_record(row.to_dict()), row["SOURCE_COUNTRY"],
            row["SOURCE_FILE"], int(row["SOURCE_ROW_NUMBER"]), row["BATCH_ID"],
        )
        for _, row in raw_df.iterrows()
    ]
    if records:
        cursor.executemany(sql, records)


def load_staging_records(cursor, valid_df: pd.DataFrame) -> None:
    columns = [
        "MEMBER_ID", "SOURCE_MEMBER_ID", "SOURCE_MEMBER_KEY", "MEMBER_NAME",
        "ENROLLMENT_DATE", "FLIGHT_DATE", "TIER_CODE", "AGENT_NAME", "STATE",
        "COUNTRY_CODE", "POST_CODE", "DOB", "IS_ACTIVE", "MEMBER_TYPE",
        "SOURCE_COUNTRY", "SOURCE_FILE", "BATCH_ID",
    ]
    sql = f"""
        INSERT INTO SKYPOINTS_DB.STAGING.STG_MEMBERS ({', '.join(columns)})
        VALUES ({', '.join(['%s'] * len(columns))})
    """
    records = []
    for _, row in valid_df.iterrows():
        values = [clean_value(row.get(column)) for column in columns]
        # Snowflake staging defines SOURCE_MEMBER_ID as VARCHAR.
        if values[1] is not None:
            values[1] = str(values[1])
        records.append(tuple(values))
    if records:
        cursor.executemany(sql, records)


def load_rejected_records(cursor, rejected_df: pd.DataFrame) -> None:
    sql = """
        INSERT INTO SKYPOINTS_DB.RAW.REJECTED_RECORDS_V2
        (REJECTION_ID, SOURCE_COUNTRY, SOURCE_FILE, SOURCE_ROW_NUMBER,
         SOURCE_MEMBER_ID, RAW_RECORD, ERROR_CODE, REJECTION_REASON, BATCH_ID)
        SELECT %s, %s, %s, %s, %s, PARSE_JSON(%s), %s, %s, %s
    """
    for _, row in rejected_df.iterrows():
        source_member_id = clean_value(row.get("SOURCE_MEMBER_ID"))
        cursor.execute(sql, (
            str(uuid.uuid4()), clean_value(row.get("SOURCE_COUNTRY")),
            clean_value(row.get("SOURCE_FILE")), int(row["SOURCE_ROW_NUMBER"]),
            str(source_member_id) if source_member_id is not None else None,
            serialize_record(row.to_dict()), clean_value(row.get("ERROR_CODE")),
            clean_value(row.get("REJECTION_REASON")), clean_value(row.get("BATCH_ID")),
        ))


def _close(connection, cursor) -> None:
    if cursor is not None:
        cursor.close()
    if connection is not None:
        connection.close()


def load_member_data(raw_df, valid_df, rejected_df):
    batch_ids = set(raw_df["BATCH_ID"].dropna().unique())
    if len(batch_ids) != 1:
        raise ValueError("Expected exactly one member batch ID.")
    batch_id = next(iter(batch_ids))

    connection = cursor = None
    try:
        connection = get_snowflake_connection()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM SKYPOINTS_DB.RAW.RAW_MEMBERS WHERE BATCH_ID = %s",
            (batch_id,),
        )
        if cursor.fetchone()[0] > 0:
            return {"status": "skipped", "message": "Member batch already loaded", "batch_id": batch_id}

        load_raw_records(cursor, raw_df)
        load_staging_records(cursor, valid_df)
        load_rejected_records(cursor, rejected_df)
        connection.commit()
        return {
            "status": "loaded", "batch_id": batch_id,
            "raw_records": len(raw_df), "valid_records": len(valid_df),
            "rejected_records": len(rejected_df),
        }
    except Exception:
        if connection is not None:
            connection.rollback()
        raise
    finally:
        _close(connection, cursor)


def load_redemption_data(file_path: str | Path, batch_id: str):
    path = Path(file_path)
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    feed_date = datetime.strptime(str(payload["feed_date"]), "%Y%m%d").date()
    transactions = payload.get("redemptions", [])
    connection = cursor = None
    try:
        connection = get_snowflake_connection()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM SKYPOINTS_DB.RAW.RAW_REDEMPTIONS WHERE BATCH_ID = %s",
            (batch_id,),
        )
        if cursor.fetchone()[0] > 0:
            return {"status": "skipped", "message": "Redemption batch already loaded", "batch_id": batch_id}

        cursor.execute(
            """INSERT INTO SKYPOINTS_DB.RAW.RAW_REDEMPTIONS
               (RAW_PAYLOAD, SOURCE_FILE, BATCH_ID)
               SELECT PARSE_JSON(%s), %s, %s""",
            (json.dumps(payload), path.name, batch_id),
        )

        records = []
        for txn in transactions:
            txn_date = datetime.strptime(str(txn["txn_date"]), "%Y%m%d").date()
            records.append((
                str(payload["member_id"]), feed_date, txn["txn_id"], txn_date,
                txn["partner"], txn["miles_redeemed"], txn["status"], batch_id,
            ))

        if records:
            cursor.executemany(
                """INSERT INTO SKYPOINTS_DB.STAGING.STG_REDEMPTIONS
                   (MEMBER_ID, FEED_DATE, TRANSACTION_ID, TRANSACTION_DATE,
                    PARTNER, MILES_REDEEMED, STATUS, BATCH_ID)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                records,
            )
        connection.commit()
        return {"status": "loaded", "batch_id": batch_id,
                "raw_json_records": 1, "flattened_transactions": len(records)}
    except Exception:
        if connection is not None:
            connection.rollback()
        raise
    finally:
        _close(connection, cursor)
