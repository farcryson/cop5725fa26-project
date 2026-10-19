# Project 1 notes for Varshith Onteddu

These notes list what worked, what cost points, tips that did not cost points, and what to do before Project 2 and 3.
Your loader is repeatable: the counts are identical after loading the 2024 slice twice (stories 297,584, comments 3,117,545, polls 41, poll options 540, users 141,430), and all 8 queries run and answer their questions.

## Score

| Area | Points | Out of | How the points were assigned |
|---|---|---|---|
| Schema design | 24 | 25 | Tables and normalization, including table comments 8/8; primary keys 4/4; foreign keys 4/5; constraints 4/4; data types 4/4 |
| ETL | 14 | 15 |  |
| Queries | 30 | 30 | q01 3, q02 3, q03 3, q04 3, q05 3, q06 3, q07 3, q08 3 (3 each); required query features 6/6 |
| Documentation | 10 | 10 | README 7/7; ER diagram 3/3 |
| Schema reviews | 10 | 10 | Diagram on main 3/3; reconstruction 1 3/3; reconstruction 2 3/3; assumption comments 1/1 |
| Review response | 3 | 5 | Discussion of the differences 1/2; categories 1/2; closing paragraph 1/1 |
| Repo hygiene | 5 | 5 |  |
| Total | 96 | 100 | |

## What worked well

- Your supertype design is careful. item contains item_id, item_type, created_at and username, and each of story, poll, comment and poll_option references it through the composite key (item_id, item_type). The `UNIQUE(item_id, item_type)` on item and the CHECK on each subtype (for example `CHECK (item_type = 'story')`) stop a row from being filed under the wrong subtype. The full load ran without a single constraint violation.
- The loader works from a clean start. A fresh database loads 3,415,710 items in about 25 minutes (1,503 seconds), and the loader is repeatable: the counts are identical after loading twice, and the second load takes 154 seconds because it reuses data/raw. `get_with_retry` (lines 103-124) retries a failed Algolia request after a growing pause, which keeps a temporary HTTP error from stopping the load. Loading through `cur.copy` in `copy_rows` (line 484) was the right choice for 3 million rows.
- schema.sql has a SQL comment naming the role of every table, and data/samples/ contains a sample of each relation (stories, comments, polls, poll options and users), as the project page asks.
- Your queries run and answer their questions. Query 07 is an anti-join (`LEFT JOIN item AS parent ... WHERE parent.item_id IS NULL`) that finds comments whose parent predates 2024, which connects directly to your slice-boundary decision. Query 08 counts poll options with a LEFT JOIN, so polls without options would still appear.
- The ER diagram agrees with schema.sql, marks username and item_id as keys, shows the 1-to-N Authors relationship, and uses notes to explain why parent_id and poll_id are plain attributes.
- COLLABORATORS.md discloses the AI tool and what it was used for.

## What cost points

### Schema design (schema.sql)

The schema is in third normal form, and the types fit the values (BIGINT ids, TIMESTAMPTZ, CHECK on points and num_comments). One item cost points.

`comment.parent_id` and `poll_option.poll_id` have no foreign key.
Your reason is sound, because parents from 2023 are outside the slice, and the project page lists "two tables that obviously relate with no foreign key between them" among the common pitfalls.
A second, nullable column keeps the original id in `parent_id` and adds the foreign key only when the parent is in the slice:

```sql
CREATE TABLE comment (
  item_id BIGINT PRIMARY KEY,
  item_type TEXT NOT NULL DEFAULT 'comment' CHECK (item_type = 'comment'),
  text TEXT,
  parent_id BIGINT NOT NULL,                        -- Hacker News id, may point before 2024
  parent_item_id BIGINT REFERENCES item (item_id),  -- the same id when the parent is in the slice
  FOREIGN KEY (item_id, item_type) REFERENCES item (item_id, item_type)
);
```

In `main()`, build `item_ids = {r["item_id"] for r in item_rows}`, add `parent_item_id` to the column list of the comment `copy_rows` call, and write `r["parent_id"] if r["parent_id"] in item_ids else None` as its value. `poll_option.poll_id` follows the same pattern with a `poll_item_id` column that references `poll (item_id)`.
A view gives the parent type without a new column:

```sql
CREATE VIEW comment_with_parent AS
SELECT c.item_id, c.parent_id, p.item_type AS parent_type
FROM comment c
LEFT JOIN item p ON p.item_id = c.parent_id;
```

The ER-to-relations lecture covers ISA hierarchies (Textbook §4.6, p. 165), and the views, constraints and triggers lecture covers views.

### ETL (load.py)

`fetch_users_parallel` (line 377) is defined, and `main()` never calls it.
`main()` builds hn_user from the cache file only (`cached_users = load_jsonl_cache(USER_CACHE)`), so a fresh clone fetches no user profiles, and `about` and `karma` are NULL for all 141,430 users (the loader prints "Users enriched from Firebase cache: 0").
data/source.md describes the Firebase user endpoint as part of the load, and the project page asks load.py to fetch every relation that data/source.md describes.
Call the function, with a switch to skip the long step:

```python
if os.environ.get("FETCH_USERS", "1") != "0":
    cached_users = fetch_users_parallel(usernames)
else:
    cached_users = load_jsonl_cache(USER_CACHE)
```

Fetching about 141,000 profiles adds a long step on the first run, and `data/raw/firebase-users.jsonl` makes later runs fast. Add `FETCH_USERS=1` to .env.example with a comment, and say in the README that `FETCH_USERS=0` leaves about and karma NULL. If you prefer to keep hn_user to usernames only, drop the two columns and the endpoint description instead.

### Review response

schema.md describes both reconstructions accurately and has a "Changes Made After Review" section. 2 items cost points.

- It does not say, for each difference, whether the diagram was ambiguous, the reviewer misread it, or the reviewer found a flaw. The differences are described reconstruction by reconstruction, and your own redesign is attributed to the 2024 boundary. Reconstruction B followed your Sep 11 diagram as drawn (Story-Has-Comment, Comment-Replies), so most of its differences from your final schema belong to your redesign. Only its reply-table key `(parent, child)` is a reviewer misread, because it lets one child have several parents against the 1 and N labels. A table makes each owner explicit:

| Difference | Reconstruction | Category | Evidence |
|---|---|---|---|
| INHERITS for the subtypes | A | diagram ambiguity | the ISA triangle does not say which translation to use (Textbook §4.6, p. 165 lists 3 strategies) |
| comment_reply table | B | my redesign | B matched the Sep 11 diagram, and I removed Comment-Replies after finding parents outside 2024 |
| author NOT NULL | B | my redesign | the Sep 11 diagram drew the author as mandatory, and the final diagram notes it as optional |
| comment_reply key (parent, child) | B | reviewer misread | the 1 and N labels on Comment-Replies allow one parent per reply |

- Several differences are missing. The author is NOT NULL in B and nullable in your final schema. B uses SERIAL and VARCHAR(255) where your schema uses BIGINT and TEXT. Neither reconstruction has item_type. Name each one and its category.

## Tips that did not cost points

### Loader

- Dead code. `normalize_user` and the `insert_*` functions (lines 213-329) are defined and never called, because COPY loads the data. Delete them so a reader does not wonder which path runs.
- Memory. `main()` keeps every parsed row in Python lists (`story_rows`, `comment_rows`, `item_rows` and the others) before the COPY calls, so memory grows with the slice. Streaming one month at a time into `copy_rows` keeps it flat. The runtime and memory cost no points.
- The README and data/source.md list 297,592 stories, 3,117,744 comments and 141,434 users, and the loader reported 297,584, 3,117,545 and 141,430. A live API changes as items are deleted, so write "about" or give the date of the pull.

### Queries

- The file names (01_top_item_authors.sql) differ from the q01.sql pattern on the project page. Keep your names, and keep the Question and Difficulty header on each file as you did.
- queries/results/01_top_item_authors.csv, 02 and 07 contain values like `b'PaulHoule'`, and data/samples/users.csv contains `b'-1'`. A clean load gives plain strings, so your results came from an earlier load where bytes were stored as text. Regenerate the results with `uv run --env-file .env run_queries.py` after the final load, and check that usernames read normally.
- Queries 3 and 4 are top-N lists that a moderation team would use less than posting-pattern queries. A window function gives the users who dominate each month, and it gives Project 3 a CTE and a window function to plan:

```sql
WITH monthly AS (
    SELECT date_trunc('month', i.created_at AT TIME ZONE 'UTC') AS month,
           i.username,
           count(*) AS comments
    FROM comment AS c
    JOIN item AS i ON i.item_id = c.item_id AND i.item_type = c.item_type
    WHERE i.username IS NOT NULL
    GROUP BY 1, 2
), ranked AS (
    SELECT month, username, comments,
           rank() OVER (PARTITION BY month ORDER BY comments DESC) AS month_rank
    FROM monthly
)
SELECT month, username, comments, month_rank
FROM ranked
WHERE month_rank <= 3
ORDER BY month, month_rank;
```

The CTE lecture and the window functions lectures cover this pattern, including top-N per group. A recursive thread-depth query over comment.parent_id is a second option, and the recursive queries lecture covers it.
- Query 01 joins hn_user although item.username already contains the name. Dropping the join and keeping `WHERE i.username IS NOT NULL` gives the same answer.

### Schema.sql

item_type is repeated in every subtype table. That is a deliberate choice for the composite foreign key and does not break 3NF, and a one-line SQL comment above `item_type` in each subtype explains it to the next reader.

### README and reconstructions

- The README gives a clear scenario, schema paragraph, load command and query runner. Add the run time (about 25 minutes on an empty cache and about 2.5 minutes with data/raw cached), the live-API caveat, and a psql line for running one query (`psql "$DATABASE_URL" -f queries/01_top_item_authors.sql`) as the project page shows. Leaving these out did not cost points.
- The README still contains the Project 0 notes and a Parquet essay. Move them into a short appendix so the Project 1 sections come first.
- Your 43.sql header names the unique-pair reading for CPS_HOUSEHOLD, but `UNIQUE(survey_year, survey_month)` (line 76) allows only one household per month, and `hrhhid` and `hrhhid2` are each UNIQUE alone (lines 68-69). The diagram marks each of the four columns as UK, so a stronger header comment would say that the reading was a guess and name the alternative (one UNIQUE constraint over all four columns).
- The "Final Design Rationale" in schema.md closes with the schema changes. Add one sentence on what changed in the diagram (the removed Has and Replies relationships and the added item_type and notes).

### Repository

The project arrives mostly in one large commit on Sep 25 ("Complete Project 1 database implementation"). This did not cost points. Smaller commits per component (schema, loader, queries) make later bisecting and review easier in Projects 2 and 3.

## Before Project 2 and 3

- Index the columns your joins and filters use. `item (username)` serves queries 01 and 02, `item (created_at)` serves the monthly queries 05 and 06, and `comment (parent_id)` would serve reply-thread queries. An index is a separate, sorted structure that the database keeps up to date on every write (Textbook Ch. 14.1). Compare `EXPLAIN (ANALYZE, BUFFERS)` before and after, and see the PostgreSQL index types lecture for partial and multi-column indexes.
- Read the plans for the monthly queries. Queries 05 and 06 join story and comment to item through (item_id, item_type), and query 06 touches 3 million comments, so check the join plan and the effect of the composite foreign key.
- Use the volume. 3.4 million items are enough for sort and join choices to matter, and the sorting and join algorithms lectures explain what EXPLAIN will show.
- Decide whether to restore foreign keys for in-slice parents, as described under Schema design.

## Next steps, ordered by value

1. Call `fetch_users_parallel` behind a `FETCH_USERS` switch, or drop about and karma and state that hn_user contains usernames only.
2. Rewrite schema.md with a category table, the missing differences, and a sentence on the diagram changes.
3. Add the parent_item_id and poll_item_id columns (or the view) so in-slice parents have foreign keys.
4. Regenerate queries/results after the final load so no `b'...'` values remain.
5. Delete the dead functions in load.py, and add the run time, the live-API caveat and the psql line to the README.
6. Add one window-function query before Project 3.
