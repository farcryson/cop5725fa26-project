import csv
import os
from pathlib import Path

import psycopg


DATABASE_URL = os.environ["DATABASE_URL"]

QUERY_DIR = Path("queries")
RESULT_DIR = QUERY_DIR / "results"

RESULT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    query_files = sorted(QUERY_DIR.glob("[0-9][0-9]_*.sql"))

    with psycopg.connect(DATABASE_URL) as conn:
        for query_file in query_files:
            print(f"Running {query_file.name}...")

            sql = query_file.read_text(encoding="utf-8")

            with conn.cursor() as cur:
                cur.execute(sql)

                columns = [
                    description.name
                    for description in cur.description
                ]

                rows = cur.fetchmany(100)

            output_file = (
                RESULT_DIR /
                f"{query_file.stem}.csv"
            )

            with output_file.open(
                "w",
                newline="",
                encoding="utf-8"
            ) as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(rows)

            print(
                f"Saved {len(rows)} rows -> "
                f"{output_file}"
            )

    print("\nAll query results generated.")


if __name__ == "__main__":
    main()