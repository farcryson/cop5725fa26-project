
import os

import psycopg


def decode_value(value):
    """Convert database byte strings into readable text."""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def run_query(sql, params=None):
    """Execute a query and return rows as dictionaries."""
    database_url = os.environ["DATABASE_URL"]

    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)

            columns = [col.name for col in cur.description]
            rows = cur.fetchall()

    return [
        {
            column: decode_value(value)
            for column, value in zip(columns, row)
        }
        for row in rows
    ]
