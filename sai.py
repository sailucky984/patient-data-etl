"""Load a validated CSV into a demo PostgreSQL database."""
import argparse
import csv
from datetime import date
import logging
import os
from pathlib import Path

FIELDS = ("patient_id", "patient_name", "gender", "date_of_birth", "city",
          "state", "region", "primary_condition", "payer_type")
LIMITS = (50, 50, 10, None, 50, 50, 50, 100, 50)

def normalize(row):
    values = [(row.get(key) or "").strip() for key in FIELDS]
    if not values[0] or not values[1]:
        raise ValueError("Missing ID or name")
    for value, limit in zip(values, LIMITS):
        if limit is not None and len(value) > limit:
            raise ValueError("Field exceeds schema limit")
    if values[3]:
        parsed = date.fromisoformat(values[3])
        if parsed.isoformat() != values[3]:
            raise ValueError("Date must be YYYY-MM-DD")
        values[3] = parsed
    return tuple(value if value != "" else None for value in values)

def run(path, connection):
    counts = dict(total=0, inserted=0, duplicates=0, rejected=0)
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        headers = reader.fieldnames or []
        if not set(FIELDS).issubset(headers) or len(headers) != len(set(headers)):
            raise ValueError("Missing or duplicate CSV headers")
        with connection.transaction(), connection.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    patient_id VARCHAR(50) PRIMARY KEY,
                    patient_name VARCHAR(50) NOT NULL,
                    gender VARCHAR(10), date_of_birth DATE,
                    city VARCHAR(50), state VARCHAR(50), region VARCHAR(50),
                    primary_condition VARCHAR(100), payer_type VARCHAR(50)
                )
            """)
            for row in reader:
                counts["total"] += 1
                try:
                    if None in row or any(row.get(k) is None for k in FIELDS):
                        raise ValueError("Malformed CSV row")
                    values = normalize(row)
                except ValueError:
                    counts["rejected"] += 1
                    continue
                cur.execute("""
                    INSERT INTO patients (
                        patient_id, patient_name, gender, date_of_birth, city,
                        state, region, primary_condition, payer_type
                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (patient_id) DO NOTHING
                """, values)
                counts["inserted" if cur.rowcount == 1 else "duplicates"] += 1
            if counts["total"] != sum(counts[k] for k in ("inserted", "duplicates", "rejected")):
                raise RuntimeError("Row reconciliation failed")
    return counts

def main():
    import psycopg
    from dotenv import load_dotenv
    load_dotenv()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    with psycopg.connect(host=os.getenv("DB_HOST", "localhost"),
                         port=os.getenv("DB_PORT", "5432"),
                         dbname=os.environ["DB_NAME"],
                         user=os.environ["DB_USER"],
                         password=os.environ["DB_PASSWORD"]) as connection:
        counts = run(args.csv_path, connection)
    logging.info("ETL summary: %s", counts)

if __name__ == "__main__":
    main()
