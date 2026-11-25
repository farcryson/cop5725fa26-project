
import os
from pathlib import Path

import psycopg


DATABASE_URL = os.environ["DATABASE_URL"]
SAMPLE_DIR = Path("final/sample")

TABLES = [
    ("hn_user", "username, about, karma"),
    ("item", "item_id, item_type, created_at, username"),
    ("story", "item_id, item_type, num_comments, points, title, url"),
    ("comment", "item_id, item_type, text, parent_id"),
    ("poll", "item_id, item_type, num_comments, points, title"),
    ("poll_option", "item_id, item_type, text, points, poll_id"),
]


def main():
    with psycopg.connect(DATABASE_URL) as conn:
        schema_sql = Path("schema.sql").read_text(
            encoding="utf-8"
        )

        with conn.cursor() as cur:
            # Create the existing Project 1 schema.
            cur.execute(schema_sql, prepare=False)

            # Load parent tables before subtype tables.
            for table, columns in TABLES:
                path = SAMPLE_DIR / f"{table}.csv"

                if not path.is_file():
                    raise FileNotFoundError(
                        f"Missing committed sample: {path}"
                    )

                sql = f"""
                    COPY {table} ({columns})
                    FROM STDIN
                    WITH (FORMAT CSV, HEADER TRUE, NULL '\\N')
                """

                with path.open("rb") as source:
                    with cur.copy(sql) as copy:
                        while chunk := source.read(1024 * 1024):
                            copy.write(chunk)

                print(f"[SAMPLE] Loaded {table}", flush=True)

        conn.commit()

    print("[SAMPLE] All six tables loaded.", flush=True)


if __name__ == "__main__":
    main()