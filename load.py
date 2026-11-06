import os
import json
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed

import psycopg
import requests
import time

DATABASE_URL = os.environ["DATABASE_URL"]
MAX_ROWS = int(os.environ.get("MAX_ROWS", "100000"))
if MAX_ROWS <= 0:
    raise ValueError("MAX_ROWS must be a positive integer")
print(f"[CONFIG] MAX_ROWS soft target (stories + comments): {MAX_ROWS:,}")
FETCH_USERS = os.environ.get("FETCH_USERS", "0") == "1"
print(f"[CONFIG] FETCH_USERS: {FETCH_USERS}")

RAW_DIR = Path("data/raw")
USER_CACHE = RAW_DIR / "firebase-users.jsonl"
ITEM_CACHE = RAW_DIR / "firebase-items.jsonl"
RAW_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://hn.algolia.com/api/v1/search_by_date"
START_2024 = 1704067200
START_2025 = 1735689600

HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{item_id}.json"

HN_USER_URL = "https://hacker-news.firebaseio.com/v0/user/{username}.json"

def fetch_month(tag, year, month):
    path = RAW_DIR / f"{tag}-{year}-{month:02d}.json"

    # Cache hit: do not redownload
    if path.exists():
        print("cached:", path)
        return path

    start = datetime(year, month, 1, tzinfo=timezone.utc)

    if month == 12:
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end = datetime(year, month + 1, 1, tzinfo=timezone.utc)

    rows = fetch_items_range(
        tag,
        int(start.timestamp()),
        int(end.timestamp())
    )

    path.write_text(
        json.dumps(rows),
        encoding="utf-8"
    )

    print(f"saved {path}: {len(rows)} rows")
    return path



def download_2024(tag, workers=8):
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(fetch_month, tag, 2024, month)
            for month in range(1, 13)
        ]

        for future in as_completed(futures):
            future.result()


# Stories and comments are fetched together, using identical time boundaries.
# Each cache file represents one COMPLETE six-hour window for one tag.
SLICE_WINDOW_SECONDS = 6 * 3600


def fetch_capped_2024(max_rows):
    stories, comments = [], []
    cursor = START_2024

    while cursor < START_2025 and len(stories) + len(comments) < max_rows:
        end = min(cursor + SLICE_WINDOW_SECONDS, START_2025)
        fetched = {}

        for tag in ("story", "comment"):
            path = RAW_DIR / f"slice-{tag}-{cursor}-{end}.json"

            if path.exists():
                print(f"[SLICE] cached: {path}")
                with path.open("r", encoding="utf-8") as fh:
                    fetched[tag] = json.load(fh)
            else:
                rows = fetch_items_range(tag, cursor, end)
                # Save only completed windows, not partially downloaded results.
                temp_path = path.with_suffix(".json.tmp")
                temp_path.write_text(json.dumps(rows), encoding="utf-8")
                temp_path.replace(path)
                fetched[tag] = rows

        stories.extend(fetched["story"])
        comments.extend(fetched["comment"])
        cursor = end
        print(
            f"[SLICE] through {datetime.fromtimestamp(cursor, timezone.utc)}: "
            f"{len(stories):,} stories + {len(comments):,} comments = "
            f"{len(stories) + len(comments):,} / {max_rows:,}"
        )

    print(
        f"[SLICE] selected {len(stories) + len(comments):,} rows, "
        f"ending at {datetime.fromtimestamp(cursor, timezone.utc)} (UTC); "
        "target is soft, so the final time window may overshoot."
    )
    return stories, comments


def load_cached_2024(tag):
    rows = []

    for month in range(1, 13):
        path = RAW_DIR / f"{tag}-2024-{month:02d}.json"

        print(f"[LOAD] Reading {path}...")

        with path.open("r", encoding="utf-8") as f:
            month_rows = json.load(f)

        rows.extend(month_rows)

        print(
            f"[LOAD] {tag} month {month:02d}: "
            f"{len(month_rows):,} rows "
            f"(total {len(rows):,})"
        )

    print(f"[LOAD] Finished {tag}: {len(rows):,} total")
    return rows


def fetch_user(username):
    response = get_with_retry(
        HN_USER_URL.format(username=username)
    )
    return response.json()

def fetch_full_item(item_id):
    response = get_with_retry(
        HN_ITEM_URL.format(item_id=item_id)
    )
    return response.json()

def get_with_retry(url, params=None, attempts=5):
    for attempt in range(attempts):
        try:
            response = requests.get(
                url,
                params=params,
                timeout=30
            )

            response.raise_for_status()
            return response

        except requests.RequestException as e:
            if attempt == attempts - 1:
                raise

            wait = 5 * (attempt + 1)

            print(f"Request failed: {e}")
            print(f"Retrying in {wait} seconds...")

            time.sleep(wait)

def fetch_items_range(tag, start_ts, end_ts):
    rows = []
    cursor = start_ts
    window = 6 * 3600  # start with 6 hours

    while cursor < end_ts:
        top = min(cursor + window, end_ts)

        params = {
            "tags": tag,
            "numericFilters": f"created_at_i>={cursor},created_at_i<{top}",
            "hitsPerPage": 1000,
        }

        response = get_with_retry(BASE_URL, params=params)
        data = response.json()

        # Too many results: make the time window smaller
        if data["nbHits"] > 1000:
            window = max(1, window // 2)
            continue

        rows.extend(data["hits"])

        print(
            f"{tag}: fetched {len(data['hits'])} "
            f"({datetime.fromtimestamp(cursor, timezone.utc)} -> "
            f"{datetime.fromtimestamp(top, timezone.utc)})"
        )

        cursor = top

        # If the window was sparse, make the next one bigger
        if data["nbHits"] < 400:
            window = min(window * 2, 31 * 86400)

        time.sleep(0.15)

    return rows



def normalize_item(row, item_type):
    return {
        "item_id": int(row["objectID"]),
        "item_type": item_type,
        "created_at": row["created_at"],
        "username": row.get("author")
    }

def normalize_story(row):
    return {
        "item_id": int(row["objectID"]),
        "item_type": "story",
        "num_comments": row["num_comments"],
        "points": row["points"],
        "title": row["title"],
        "url": row.get("url")
    }

def normalize_poll(row):
    return {
        "item_id": int(row["objectID"]),
        "item_type": "poll",
        "num_comments": row["num_comments"],
        "points": row["points"],
        "title": row["title"]
    }

def normalize_comment(row):
    return {
        "item_id": int(row["objectID"]),
        "item_type": "comment",
        "text": row.get("comment_text"),
        "parent_id": int(row["parent_id"])
    }

def normalize_poll_option(full):
    return {
        "item_id": int(full["id"]),
        "item_type": "poll_option",
        "text": full.get("text"),
        "points": full.get("score", 0),
        "poll_id": full["poll"]
    }


def normalize_user(data):
    return {
        "username": data["id"],
        "about": data.get("about"),
        "karma": data["karma"]
    }


def insert_users(conn, rows):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO hn_user (username, about, karma)
            VALUES (%s, %s, %s)            
            """,
            [
                (r["username"], r["about"], r["karma"])
                for r in rows
            ]
        )

def insert_items(conn, rows):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO item (item_id, item_type, created_at, username)
            VALUES (%s, %s, %s, %s)            
            """,
            [
                (
                    r["item_id"],
                    r["item_type"],
                    r["created_at"],
                    r["username"]
                )
                for r in rows
            ]
        )

def insert_stories(conn, rows):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO story
              (item_id, item_type, num_comments, points, title, url)
            VALUES (%s, %s, %s, %s, %s, %s)            
            """,
            [
                (
                    r["item_id"],
                    r["item_type"],
                    r["num_comments"],
                    r["points"],
                    r["title"],
                    r["url"]
                )
                for r in rows
            ]
        )

def insert_polls(conn, rows):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO poll
              (item_id, item_type, num_comments, points, title)
            VALUES (%s, %s, %s, %s, %s)            
            """,
            [
                (
                    r["item_id"],
                    r["item_type"],
                    r["num_comments"],
                    r["points"],
                    r["title"],
                )
                for r in rows
            ]
        )
def insert_comments(conn, rows):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO comment
              (item_id, item_type, text, parent_id)
            VALUES (%s, %s, %s, %s)            
            """,
            [
                (
                    r["item_id"],
                    r["item_type"],
                    r["text"],
                    r["parent_id"],
                )
                for r in rows
            ]
        )

def insert_poll_options(conn, rows):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO poll_option
              (item_id, item_type, text, points, poll_id)
            VALUES (%s, %s, %s, %s, %s)            
            """,
            [
                (
                    r["item_id"],
                    r["item_type"],
                    r["text"],
                    r["points"],
                    r["poll_id"],
                )
                for r in rows
            ]
        )


def print_counts(conn):
    tables = [
        "hn_user",
        "item",
        "story",
        "comment",
        "poll",
        "poll_option",
    ]

    with conn.cursor() as cur:
        for table in tables:
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            count = cur.fetchone()[0]
            print(f"{table}: {count}")

def run_schema(conn):
    sql = Path("schema.sql").read_text()
    with conn.cursor() as cur:
        cur.execute(sql, prepare=False)
    conn.commit()


def load_jsonl_cache(path):
    cache = {}

    if not path.exists():
        return cache

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            record = json.loads(line)
            cache[str(record["key"])] = record["data"]

    return cache


def append_jsonl_cache(path, key, data):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({
            "key": str(key),
            "data": data
        }) + "\n")


def fetch_users_parallel(usernames, workers=64):
    cache = load_jsonl_cache(USER_CACHE)

    missing = [
        username
        for username in usernames
        if username not in cache
    ]

    print("\n===== USERS =====")
    print(f"Already cached: {len(usernames) - len(missing):,}")
    print(f"Need to fetch: {len(missing):,}")
    print(f"Workers: {workers}")

    if not missing:
        return cache

    def worker(username):
        return username, fetch_user(username)

    with USER_CACHE.open("a", encoding="utf-8") as fh:
        with ThreadPoolExecutor(max_workers=workers) as pool:

            for i, (username, data) in enumerate(
                pool.map(worker, missing),
                1
            ):
                cache[username] = data

                fh.write(
                    json.dumps({
                        "key": username,
                        "data": data
                    }) + "\n"
                )

                # flush periodically so progress survives crashes
                if i % 500 == 0:
                    fh.flush()

                    print(
                        f"Users fetched: "
                        f"{i:,}/{len(missing):,} "
                        f"({i / len(missing) * 100:.1f}%)"
                    )

    print("Finished fetching users")

    return cache


def fetch_poll_options_parallel(poll_options, workers=32):
    cache = load_jsonl_cache(ITEM_CACHE)

    ids = [
        int(row["objectID"])
        for row in poll_options
    ]

    missing = [
        item_id
        for item_id in ids
        if str(item_id) not in cache
    ]

    print(
        f"\n===== POLL OPTIONS =====\n"
        f"Cached Firebase items: {len(ids) - len(missing):,}\n"
        f"Need to fetch: {len(missing):,}\n"
    )

    if missing:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {
                executor.submit(fetch_full_item, item_id): item_id
                for item_id in missing
            }

            completed = 0

            for future in as_completed(futures):
                item_id = futures[future]

                try:
                    data = future.result()
                except Exception as e:
                    print(f"FAILED item {item_id}: {e}")
                    raise

                cache[str(item_id)] = data
                append_jsonl_cache(
                    ITEM_CACHE,
                    item_id,
                    data
                )

                completed += 1

                if completed % 100 == 0:
                    print(
                        f"Poll options fetched: "
                        f"{completed:,}/{len(missing):,}"
                    )

    return cache


def copy_rows(conn, table, columns, rows):
    print(f"\n[DB] Loading {table}...")

    count = 0

    with conn.cursor() as cur:
        with cur.copy(
            f"COPY {table} ({', '.join(columns)}) FROM STDIN"
        ) as cp:

            for count, row in enumerate(rows, 1):
                cp.write_row(row)

                if count % 100000 == 0:
                    print(f"[DB] {table}: {count:,} rows")

    print(f"[DB] Finished {table}: {count:,} rows")


def main():
    with psycopg.connect(DATABASE_URL) as conn:
        run_schema(conn)

        # Keep the small poll/poll-option acquisition path unchanged.
        download_2024("poll", workers=4)
        download_2024("pollopt", workers=4)

        print("\n===== LOADING RAW FILES =====")
        stories, comments = fetch_capped_2024(MAX_ROWS)
        polls = load_cached_2024("poll")
        poll_options = load_cached_2024("pollopt")

        print("\n===== NORMALIZING STORIES =====")
        story_rows = [normalize_story(r) for r in stories]
        print(f"Normalized {len(story_rows):,} stories")

        print("\n===== NORMALIZING COMMENTS =====")
        comment_rows = [normalize_comment(r) for r in comments]
        print(f"Normalized {len(comment_rows):,} comments")

        print("\n===== NORMALIZING POLLS =====")
        poll_rows = [normalize_poll(r) for r in polls]
        print(f"Normalized {len(poll_rows):,} polls")

        print("\n===== FETCHING POLL OPTION DETAILS =====")

        poll_option_cache = fetch_poll_options_parallel(
            poll_options,
            workers=32
        )

        poll_option_rows = [
            normalize_poll_option(
                poll_option_cache[str(int(row["objectID"]))]
            )
            for row in poll_options
        ]

        print(
            f"Normalized {len(poll_option_rows):,} poll options"
        )

        print("\n===== BUILDING ITEM ROWS =====")

        item_rows = []

        for item_type, source in [
            ("story", stories),
            ("comment", comments),
            ("poll", polls),
            ("poll_option", poll_options),
        ]:
            print(f"Building {item_type} items...")

            for i, row in enumerate(source, 1):
                item_rows.append(normalize_item(row, item_type))

                if i % 100000 == 0:
                    print(
                        f"  {item_type}: "
                        f"{i:,}/{len(source):,}"
                    )

        print(f"Total items: {len(item_rows):,}")

        # A chronological slice alone cannot guarantee parent references exist.
        selected_item_ids = {r["item_id"] for r in item_rows}
        missing_parent_count = sum(
            1 for r in comment_rows if r["parent_id"] not in selected_item_ids
        )
        print(
            f"[CHECK] Comments whose parent is outside selected items: "
            f"{missing_parent_count:,}"
        )


        usernames = sorted({
            row["username"]
            for row in item_rows
            if row["username"] is not None
        })

        if FETCH_USERS:
            print("\n===== FETCHING USER PROFILES =====")
            cached_users = fetch_users_parallel(usernames)
        else:
            print("\n===== BUILDING USERS FROM CACHE =====")
            cached_users = load_jsonl_cache(USER_CACHE)

        user_rows = []

        cached_count = 0
        placeholder_count = 0

        for username in usernames:
            data = cached_users.get(username)

            if data is None:
                user_rows.append({
                    "username": username,
                    "about": None,
                    "karma": None
                })
                placeholder_count += 1
            else:
                user_rows.append({
                    "username": username,
                    "about": data.get("about"),
                    "karma": data.get("karma")
                })
                cached_count += 1

        print(f"Users total: {len(user_rows):,}")
        print(f"Users enriched from Firebase cache: {cached_count:,}")
        print(f"Users with NULL about/karma: {placeholder_count:,}")

        print("stories:", len(story_rows))
        print("comments:", len(comment_rows))
        print("polls:", len(poll_rows))
        print("poll options:", len(poll_option_rows))
        print("items:", len(item_rows))
        print("users:", len(user_rows))


        copy_rows(
    conn,
    "hn_user",
    ["username", "about", "karma"],
    (
        (r["username"], r["about"], r["karma"])
        for r in user_rows
    )
)

        copy_rows(
            conn,
            "item",
            ["item_id", "item_type", "created_at", "username"],
            (
                (
                    r["item_id"],
                    r["item_type"],
                    r["created_at"],
                    r["username"]
                )
                for r in item_rows
            )
        )

        copy_rows(
            conn,
            "story",
            [
                "item_id",
                "item_type",
                "num_comments",
                "points",
                "title",
                "url"
            ],
            (
                (
                    r["item_id"],
                    r["item_type"],
                    r["num_comments"],
                    r["points"],
                    r["title"],
                    r["url"]
                )
                for r in story_rows
            )
        )

        copy_rows(
            conn,
            "poll",
            [
                "item_id",
                "item_type",
                "num_comments",
                "points",
                "title"
            ],
            (
                (
                    r["item_id"],
                    r["item_type"],
                    r["num_comments"],
                    r["points"],
                    r["title"]
                )
                for r in poll_rows
            )
        )

        copy_rows(
            conn,
            "comment",
            ["item_id", "item_type", "text", "parent_id"],
            (
                (
                    r["item_id"],
                    r["item_type"],
                    r["text"],
                    r["parent_id"]
                )
                for r in comment_rows
            )
        )

        copy_rows(
            conn,
            "poll_option",
            ["item_id", "item_type", "text", "points", "poll_id"],
            (
                (
                    r["item_id"],
                    r["item_type"],
                    r["text"],
                    r["points"],
                    r["poll_id"]
                )
                for r in poll_option_rows
            )
        )


        conn.commit()

        print("Full load completed successfully")

        print_counts(conn)


if __name__ == "__main__":
    load_start = time.perf_counter()
    try:
        main()
    finally:
        elapsed = time.perf_counter() - load_start
        print(f"[TIMING] Full loader elapsed: {elapsed:.1f} seconds ({elapsed / 60:.2f} minutes)")