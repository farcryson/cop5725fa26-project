
import os
from pathlib import Path

import psycopg


DATABASE_URL = os.environ["DATABASE_URL"]
OUTPUT_DIR = Path("final/sample")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TABLES = [
    ("hn_user", "username, about, karma", "username"),
    ("item", "item_id, item_type, created_at, username", "item_id"),
    ("story", "item_id, item_type, num_comments, points, title, url", "item_id"),
    ("comment", "item_id, item_type, text, parent_id", "item_id"),
    ("poll", "item_id, item_type, num_comments, points, title", "item_id"),
    ("poll_option", "item_id, item_type, text, points, poll_id", "item_id"),
]


def main():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            # All selections are deterministic and read-only.
            # The selected IDs exist only in this database session.
            cur.execute("""
                CREATE TEMP TABLE sample_ids AS
                WITH ranked_stories AS (
                    SELECT
                        s.item_id,
                        ROW_NUMBER() OVER (
                            PARTITION BY DATE(i.created_at AT TIME ZONE 'UTC')
                            ORDER BY s.points DESC NULLS LAST, s.item_id
                        ) AS rn
                    FROM story s
                    JOIN item i ON i.item_id = s.item_id
                    WHERE i.created_at >= '2024-01-01'
                      AND i.created_at < '2024-01-11'
                ),
                ranked_comments AS (
                    SELECT
                        c.item_id,
                        ROW_NUMBER() OVER (
                            PARTITION BY DATE(i.created_at AT TIME ZONE 'UTC')
                            ORDER BY c.item_id
                        ) AS rn
                    FROM comment c
                    JOIN item i ON i.item_id = c.item_id
                    WHERE i.created_at >= '2024-01-01'
                      AND i.created_at < '2024-01-11'
                )
                SELECT item_id
                FROM ranked_stories
                WHERE rn <= 40

                UNION

                SELECT item_id
                FROM ranked_comments
                WHERE rn <= 150

                UNION

                SELECT item_id
                FROM comment
                WHERE parent_id = 38842975

                UNION

                SELECT 38842975

                UNION

                SELECT item_id FROM poll

                UNION

                SELECT item_id FROM poll_option
            """)

            cur.execute(
                "CREATE UNIQUE INDEX ON sample_ids (item_id)"
            )

            counts = {}

            for table, columns, order_column in TABLES:
                if table == "hn_user":
                    where_clause = """
                        WHERE username IN (
                            SELECT DISTINCT i.username
                            FROM item i
                            JOIN sample_ids s ON s.item_id = i.item_id
                            WHERE i.username IS NOT NULL
                        )
                    """
                else:
                    where_clause = """
                        WHERE item_id IN (
                            SELECT item_id FROM sample_ids
                        )
                    """

                cur.execute(
                    f"SELECT COUNT(*) FROM {table} {where_clause}"
                )
                counts[table] = cur.fetchone()[0]

            total = sum(counts.values())

            print("\n===== SAMPLE COUNTS =====")
            for table, count in counts.items():
                print(f"{table}: {count:,}")

            print(f"TOTAL: {total:,}")

            if total > 10000:
                raise RuntimeError(
                    f"Sample exceeds 10,000 rows: {total:,}"
                )

            for table, columns, order_column in TABLES:
                if table == "hn_user":
                    where_clause = """
                        WHERE username IN (
                            SELECT DISTINCT i.username
                            FROM item i
                            JOIN sample_ids s ON s.item_id = i.item_id
                            WHERE i.username IS NOT NULL
                        )
                    """
                else:
                    where_clause = """
                        WHERE item_id IN (
                            SELECT item_id FROM sample_ids
                        )
                    """

                output_path = OUTPUT_DIR / f"{table}.csv"

                copy_sql = f"""
                    COPY (
                        SELECT {columns}
                        FROM {table}
                        {where_clause}
                        ORDER BY {order_column}
                    )
                    TO STDOUT
                    WITH (FORMAT CSV, HEADER TRUE, NULL '\\N')
                """

                with output_path.open("wb") as output:
                    with cur.copy(copy_sql) as copy:
                        for chunk in copy:
                            output.write(chunk)

                print(f"Exported {output_path}")

            print("\nSample export completed successfully.")


if __name__ == "__main__":
    main()