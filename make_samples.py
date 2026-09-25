import csv
import json
import os
from pathlib import Path

import psycopg


DATABASE_URL = os.environ["DATABASE_URL"]

RAW_DIR = Path("data/raw")
SAMPLE_DIR = Path("data/samples")
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


def first_rows_from_monthly(tag, limit=1000):
    rows = []

    for month in range(1, 13):
        path = RAW_DIR / f"{tag}-2024-{month:02d}.json"

        if not path.exists():
            raise FileNotFoundError(f"Missing raw file: {path}")

        with path.open("r", encoding="utf-8") as f:
            month_rows = json.load(f)

        remaining = limit - len(rows)
        rows.extend(month_rows[:remaining])

        if len(rows) >= limit:
            break

    return rows


def write_dict_csv(path, rows):
    if not rows:
        print(f"No rows for {path}")
        return

    fieldnames = []

    for row in rows:
        for key in row.keys():
            if key not in fieldnames:
                fieldnames.append(key)

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows -> {path}")


def write_db_sample(conn, table, output_name, order_by, limit=1000):
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT * FROM {table} ORDER BY {order_by} LIMIT %s",
            (limit,)
        )

        columns = [description.name for description in cur.description]
        rows = cur.fetchall()

    path = SAMPLE_DIR / output_name

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows -> {path}")


def main():
    print("===== GENERATING RAW SOURCE SAMPLES =====")

    stories = first_rows_from_monthly("story", 1000)
    comments = first_rows_from_monthly("comment", 1000)
    polls = first_rows_from_monthly("poll", 1000)

    write_dict_csv(
        SAMPLE_DIR / "stories.csv",
        stories
    )

    write_dict_csv(
        SAMPLE_DIR / "comments.csv",
        comments
    )

    write_dict_csv(
        SAMPLE_DIR / "polls.csv",
        polls
    )

    print("\n===== GENERATING FINAL RELATION SAMPLES =====")

    with psycopg.connect(DATABASE_URL) as conn:
        write_db_sample(
            conn,
            "hn_user",
            "users.csv",
            "username",
            1000
        )

        write_db_sample(
            conn,
            "poll_option",
            "poll_options.csv",
            "item_id",
            1000
        )

    print("\n===== SAMPLE GENERATION COMPLETE =====")


if __name__ == "__main__":
    main()