# SkyPoints – Data Engineering Project

## 1. Overview

SkyPoints is a hands-on data engineering practice project. It demonstrates ingestion, standardization, validation, Snowflake loading, SQL transformations, batch identification, and basic automated testing for member and redemption data.

The project uses Python and Pandas for ingestion and preprocessing, Snowflake for storage and SQL transformations, and pytest for automated tests.

## 2. Architecture

```text
AUS.xlsx ─┐
USA.xlsx ─┼──> Python ingestion -> normalization -> validation
IND.xlsx ─┘                                  |             |
                                      Valid records   Rejected records
                                             |             |
                                             v             v
                                      RAW / STAGING    RAW rejected table
                                             |
                                             v
                                    SQL transformations
                                             |
                                             v
                                  Country-specific targets

redemptions_sample.json -> Python JSON loader -> RAW_REDEMPTIONS
                                              -> JSON flattening
                                              -> STG_REDEMPTIONS
```

## 3. Technology

- Python 3.10+
- Pandas, NumPy, openpyxl
- Snowflake and Snowflake Connector for Python
- SQL
- pytest
- Git

## 4. Project structure

```text
SkyPoints-Project/
├── data/
│   └── raw/                     # Local input data; excluded from Git
├── src/
│   ├── __init__.py
│   ├── batch_ids.py
│   ├── ingestion.py
│   ├── normalization.py
│   ├── snowflake_connection.py
│   └── snowflake_loader.py
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_process_members.sql
│   ├── 03_latest_record_wins_demo.sql
│   ├── 04_process_redemptions.sql
│   └── 05_data_quality_checks.sql
├── tests/
│   ├── conftest.py
│   ├── test_batch_ids.py
│   ├── test_ingestion.py
│   └── test_normalization.py
├── docs/
│   └── data_dictionary.md
├── .env.example
├── .gitignore
├── inspect_data.py
├── pytest.ini
├── README.md
├── requirements.txt
├── run_pipeline.py
└── test_connection.py
```

## 5. Main capabilities

### Member ingestion and standardization

- Reads Australia, USA, and India Excel files.
- Adds source country, source file, and source row metadata.
- Maps country-specific column names to a canonical schema.
- Parses country-specific date formats, including USA `MMDDYYYY` values.
- Creates country-scoped member keys such as `AUS:1` and `IND:1`.
- Separates accepted and rejected records with rejection reasons.

### Snowflake loading

- Preserves source member rows in `RAW.RAW_MEMBERS`.
- Loads accepted standardized rows into `STAGING.STG_MEMBERS`.
- Stores rejected rows in `RAW.REJECTED_RECORDS_V2`.
- Uses a transaction for each member batch and rolls back on failure.

### Redemption processing

- Reads the nested JSON feed.
- Preserves the complete payload in `RAW.RAW_REDEMPTIONS`.
- Flattens transactions into `STAGING.STG_REDEMPTIONS`.

### SQL transformations and checks

- Calculates member age and 90-day flight inactivity flag.
- Loads members into country-specific target tables.
- Includes a synthetic latest-source-update-wins example.
- Includes SQL checks for missing values, duplicates, invalid dates, country routing, rejected rows, and redemption values.

## 6. Snowflake objects

Database: `SKYPOINTS_DB`

| Schema | Purpose |
|---|---|
| `RAW` | Original source payloads and rejected records |
| `STAGING` | Standardized member and flattened redemption records |
| `TARGET` | Country-specific member targets |

Main tables include `RAW_MEMBERS`, `RAW_REDEMPTIONS`, `REJECTED_RECORDS_V2`, `STG_MEMBERS`, `STG_REDEMPTIONS`, `TARGET_IND`, `TARGET_USA`, and `TARGET_AUS`.

## 7. Setup

### Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Configure Snowflake credentials

Copy `.env.example` to `.env` and enter your own account details. Never commit `.env` or share credentials.

The connector uses password authentication when `SNOWFLAKE_PASSWORD` is set; otherwise it uses browser-based external authentication.

### Add input data

Place the following files in `data/raw/`:

- `AUS.xlsx`
- `USA.xlsx`
- `IND.xlsx`
- `redemptions_sample.json`

These source files are intentionally not included in this repository. Do not upload assessment data or any confidential/company data unless you have permission to share it.

## 8. Execution order

1. In a Snowflake worksheet, execute `sql/01_create_tables.sql`.
2. Run the Python ingestion pipelines:

   ```powershell
   python run_pipeline.py
   ```

3. Execute `sql/02_process_members.sql`.
4. Execute `sql/03_latest_record_wins_demo.sql` to see the separate synthetic cross-country example.
5. Execute `sql/04_process_redemptions.sql` to inspect redemption transactions and possible member matches.
6. Execute `sql/05_data_quality_checks.sql`.

Optional local inspection and connectivity check:

```powershell
python inspect_data.py
python test_connection.py
```

## 9. Automated tests

Run:

```powershell
pytest -v
```

The tests use temporary Excel files and in-memory Pandas fixtures. They do not require the private `data/raw/` files or a live Snowflake connection.

The project test suite covers:

- Three-country Excel ingestion and source metadata.
- Normalization and valid/rejected record separation.
- USA date parsing.
- Deterministic and separate member/redemption batch IDs.

## 10. Demonstrated sample outcome

In the small local sample previously used for this project:

- 9 member source rows were read.
- 8 member rows passed the implemented validation rules.
- 1 member row was rejected due to an invalid enrollment date.
- 1 redemption JSON payload contained 2 transactions.
- 8 Python tests passed.

These are sample-run observations, not guaranteed outcomes for different input files.

## 11. Important design notes and limitations

- Member identifiers are country-scoped because source IDs can repeat between countries.
- Member and redemption batches have separate deterministic content-based IDs.
- Duplicate-load protection checks whether the batch already exists. This check-then-insert approach is not concurrency-safe; production use would need stronger coordination or enforced idempotency.
- The current member target merge uses latest ingestion time as its precedence rule. It does not claim to use source-update time because the current input files do not supply a reliable source update timestamp.
- The sample redemption feed contains a member ID but no source-country identifier. A source member ID may therefore match more than one country. The redemption SQL reports candidate matches rather than silently selecting an arbitrary member. A definitive join requires country/source-system context or a globally unique member ID in the feed.
- The validation rules are intentionally limited to the implemented checks. Production use would require agreed business rules, stronger data-quality handling, orchestration, monitoring, security controls, and CI/CD.

## 12. Project purpose

This is a learning and demonstration project built to practice Python-based ingestion, SQL transformations, Snowflake integration, data quality, testing, and explaining engineering trade-offs.
