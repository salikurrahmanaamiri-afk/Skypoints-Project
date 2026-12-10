# SkyPoints data dictionary

This document summarizes the canonical fields used by the practice pipeline. Actual source files can contain different names and optional columns; `src/normalization.py` defines the mappings.

## Canonical member staging fields

| Field | Meaning |
|---|---|
| `MEMBER_ID` | Country-scoped member identifier, for example `AUS:1`. |
| `SOURCE_MEMBER_ID` | Identifier as supplied by the source country system. |
| `SOURCE_MEMBER_KEY` | Current canonical source key; mirrors `MEMBER_ID`. |
| `MEMBER_NAME` | Standardized member name. |
| `TIER_CODE` | Source loyalty tier code. |
| `DOB` | Date of birth, nullable. |
| `ENROLLMENT_DATE` | Enrollment date; required by current validation. |
| `FLIGHT_DATE` | Most recent/source flight date available in the input. |
| `MEMBER_TYPE` | Optional member type, such as Individual or Corporate code. |
| `COUNTRY_CODE` | Country value, defaulted from source country when absent. |
| `SOURCE_COUNTRY` | Country feed identifier: `AUS`, `USA`, or `IND`. |
| `SOURCE_FILE` | Original input filename. |
| `SOURCE_ROW_NUMBER` | One-based row number within the source file. |
| `BATCH_ID` | Deterministic identifier for the input batch. |
| `AGE` | Derived in Snowflake SQL from DOB. |
| `STALE_MEMBER` | Derived flag: flight date more than 90 days old. |

## Redemption fields

| Field | Meaning |
|---|---|
| `MEMBER_ID` | Member identifier as supplied by the redemption feed. The sample feed does not include country context. |
| `FEED_DATE` | Date the redemption feed was produced. |
| `TRANSACTION_ID` | Redemption transaction identifier. |
| `TRANSACTION_DATE` | Date of the redemption transaction. |
| `PARTNER` | Redemption partner name/code. |
| `MILES_REDEEMED` | Miles used in the transaction. |
| `STATUS` | Transaction status from the source feed. |

## Validation currently implemented in Python

A member row is rejected if its source member ID is missing, its member name is missing/blank, or its enrollment date cannot be parsed. A missing DOB alone does not reject a row. Other checks are available in `sql/05_data_quality_checks.sql`.
