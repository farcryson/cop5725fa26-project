
import os
import subprocess
import sys
from pathlib import Path

import psycopg


DATABASE_URL = os.environ["DATABASE_URL"]
DATA_MODE = os.environ.get("DATA_MODE", "sample").lower()

if DATA_MODE not in ("sample", "full"):
    raise ValueError("DATA_MODE must be 'sample' or 'full'")


def already_initialized():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT to_regclass('public.final_setup_complete')"
            )
            return cur.fetchone()[0] is not None


def apply_project3_indexes():
    sql = Path("schema-changes.sql").read_text(
        encoding="utf-8"
    )

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, prepare=False)
        conn.commit()

    print("[INIT] Project 3 indexes applied.", flush=True)


def mark_initialized():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE final_setup_complete (
                    initialized_at TIMESTAMPTZ
                    NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                "INSERT INTO final_setup_complete DEFAULT VALUES"
            )
        conn.commit()


def main():
    if already_initialized():
        print(
            "[INIT] Database already initialized. Skipping load.",
            flush=True,
        )
        return

    if DATA_MODE == "sample":
        print("[INIT] Loading committed sample.", flush=True)
        command = [sys.executable, "final/load_sample.py"]
    else:
        print("[INIT] Loading full dataset.", flush=True)
        command = [sys.executable, "load.py"]

    subprocess.run(command, check=True)

    apply_project3_indexes()
    mark_initialized()

    print(
        f"[INIT] Database setup complete. Mode: {DATA_MODE}",
        flush=True,
    )


if __name__ == "__main__":
    main()