SkyPoints – Data Engineering Practice Project

1. Project Overview

SkyPoints is a data engineering practice project that demonstrates how to ingest, standardize, validate, transform and load member and redemption data from multiple country-specific sources into Snowflake.

The project uses Python for ingestion and preprocessing, Snowflake for storage and SQL transformations, and pytest for basic validation.

2. Architecture
```text
AUS.xlsx ─┐
USA.xlsx ─┼──> Python Ingestion
IND.xlsx ─┘  |
             v
     Data Normalization
            |
      Data Validation
         /         \
    Valid Data  Rejected Data
        \ /
         v
   Snowflake RAW
         |
         v
 Snowflake STAGING
         |
         v
 SQL Transformations
         |
         v
 Country-specific Targets

--> Redemption data follows a separate ingestion path:

redemptions_sample.json
         |
         v
 Python JSON Loader
        |
         v
 RAW_REDEMPTIONS
         |
         v
 JSON Flattening
         |
         v
 STG_REDEMPTIONS
```
3. Technology Stack

- Python
- Pandas
- Snowflake
- Snowflake Connector for Python
- SQL
- pytest
- Git

4. Project Structure
```text
SkyPoints-Project/
│
├── data/
│ └── raw/ # Input files (excluded from Git)
│
├── src/
│ ├── ingestion.py
│ ├── normalization.py
│ ├── snowflake_connection.py
│ └── snowflake_loader.py
│
├── sql/
│ ├── 01_create_tables.sql
│ ├── 02_process_members.sql
│ ├── 03_latest_record_wins_demo.sql
│ ├── 04_process_redemptions.sql
│ └── 05_data_quality_checks.sql
│
├── tests/
│ ├── test_ingestion.py
│ ├── test_normalization.py
│ └── test_batch_ids.py
│
├── docs/
├── run_pipeline.py
├── inspect_data.py
├── test_connection.py
├── pytest.ini
├── .gitignore
└── README.md
```
5. Key Features

Member Data Ingestion

- Reads Excel files from Australia, USA and India.
- Adds source-country and source-file metadata.
- Combines records into a common dataset.

Data Normalization and Validation

- Maps country-specific column names into a standard schema.
- Parses different date formats.
- Generates country-scoped member IDs.
- Separates valid and rejected records.
- Captures rejection reasons.

Snowflake Integration

- Loads original member records into the RAW layer.
- Loads validated records into STAGING.
- Stores rejected records separately.
- Uses transactions to commit or roll back the member batch.

Redemption Processing

- Reads nested redemption JSON.
- Preserves the original payload in RAW.
- Flattens redemption transactions into STAGING.

SQL Transformations

- Calculates member age.
- Identifies stale members using a 90-day flight inactivity threshold.
- Routes members into country-specific target tables.
- Demonstrates latest-record-wins processing.

Batch Management

- Generates deterministic batch identifiers using SHA-256.
- Prevents previously loaded batches from being loaded again.

Data Quality

Includes 13 SQL checks covering missing values, duplicate keys, invalid dates, country mismatches, rejected records and redemption validation.

6. Snowflake Database Design

Database: "SKYPOINTS_DB"

Schema| Purpose
RAW| Original source data and rejected records
STAGING| Standardized and validated data
TARGET| Country-specific member target tables

Key tables:

- "RAW_MEMBERS"
- "RAW_REDEMPTIONS"
- "REJECTED_RECORDS_V2"
- "STG_MEMBERS"
- "STG_REDEMPTIONS"
- "TARGET_IND"
- "TARGET_USA"
- "TARGET_AUS"

7. Setup and Execution

Prerequisites

- Python 3.10 or later
- Snowflake account
- Snowflake warehouse and database permissions

Install dependencies

pip install pandas numpy openpyxl pytest snowflake-connector-python python-dotenv

Configure credentials

Create a ".env" file in the project root:

SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=your_warehouse
SNOWFLAKE_DATABASE=SKYPOINTS_DB
SNOWFLAKE_SCHEMA=your_schema
SNOWFLAKE_ROLE=your_role

Do not commit ".env" or credentials to Git.

Prepare source data

Place the following files in "data/raw/":

- "AUS.xlsx"
- "USA.xlsx"
- "IND.xlsx"
- "redemptions_sample.json"

Create Snowflake objects

Execute:

1. "01_create_tables.sql"

Load source data

Run the Python pipeline:

python run_pipeline.py

This loads member and redemption data into the RAW and STAGING layers.

Execute SQL transformations

After loading the data, execute:

1. "02_process_members.sql"
2. "03_latest_record_wins_demo.sql"
3. "04_process_redemptions.sql"
4. "05_data_quality_checks.sql"

Run automated tests

pytest -v

8. Validation Results

Test results from the current practice dataset:

- 9 raw member records processed.
- 8 valid member records.
- 1 rejected member record.
- 1 redemption JSON payload loaded.
- 2 redemption transactions flattened.
- 8 automated Python tests passed.

The rejected record demonstrates handling of an invalid enrollment date.

The SQL data quality checks returned no issues for the tested duplicate, missing-value, country-routing and redemption validation checks.

9. Design Considerations

- Source metadata is retained for traceability.
- Country-specific member IDs prevent collisions between source systems.
- Original redemption JSON is preserved before flattening.
- Rejected records are stored with error codes and rejection reasons.
- Database transactions protect the member-loading operation from partial commits.
- Batch identifiers support repeat-run detection.

10. Current Scope and Limitations

This is a practice implementation using a small sample dataset.

- The source data is not representative of production-scale volumes.
- Duplicate-load protection uses a batch existence check; concurrent executions would require stronger coordination.
- Data validation covers the implemented business rules, not every possible data-quality scenario.
- Production deployment, orchestration, monitoring and automated CI/CD are outside the current scope.

11. Author

Developed as a hands-on Data Engineering practice project to demonstrate Python-based ingestion, SQL transformations, Snowflake integration, data quality and testing.
