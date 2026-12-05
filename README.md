# Healthcare CSV ETL | Python + PostgreSQL

A portfolio demonstration of a repeatable batch ingestion pipeline for synthetic patient records. It validates CSV inputs, normalizes fields, loads PostgreSQL using parameterized queries, and reports inserted, duplicate and rejected counts.

## Architecture

```mermaid
flowchart LR
  A[CSV input] --> B[Schema and row validation]
  B -->|valid| C[PostgreSQL transaction]
  B -->|invalid| D[Reject count]
  C --> E[Run summary]
```

## Quick start

Requires Python 3.10+ and PostgreSQL. Use a dedicated demo database, not a production database.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with credentials for a local demo database
python sai.py data/sample_patients.csv
python -m unittest discover -s tests -v
```

Windows: activate with `.venv\Scripts\activate`.

## Data contract

Nine required headers: patient_id, patient_name, gender, date_of_birth, city, state, region, primary_condition, payer_type. ID and name must be nonblank; dates must be ISO YYYY-MM-DD when present. Text lengths follow the table schema. Extra columns are ignored. Duplicate IDs use first-write-wins semantics.

## Demonstration

The sample CSV includes two valid unique IDs, one repeated ID and one invalid row. On an empty demo database, the expected summary is total=4, inserted=2, duplicates=1, rejected=1. Running it again should insert zero records. These are expected results, not measured production metrics.

## Reliability and privacy

- A single database transaction rolls back on unexpected database errors.
- Input rows are validated before insertion; row-level validation errors are counted without logging patient details.
- Database credentials are loaded from environment variables; never commit real credentials or patient data.
- Unit tests exercise validation and normalization. A live PostgreSQL integration test remains a future extension.
- Row-wise inserts are suitable for this small demonstration; bulk COPY, staging and orchestration are future scaling extensions.

## Repository layout

- `sai.py`: command-line ETL entry point
- `tests/`: automated validation tests
- `data/sample_patients.csv`: fictional records only
- `.env.example`: local configuration template
- `requirements.txt`: runtime dependencies

## Skills demonstrated

Python, CSV processing, PostgreSQL, transactional loading, data quality, idempotency, configuration management and testing.
