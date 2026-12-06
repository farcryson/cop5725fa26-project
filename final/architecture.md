# Hacker News Analytics Dashboard - Architecture

## System Architecture

```mermaid
flowchart TD
    A["User's Web Browser"] --> B["Streamlit Dashboard<br/>final/dashboard/app.py"]
    B --> C["SQL Queries<br/>final/dashboard/queries.py"]
    C --> D["PostgreSQL Access<br/>final/dashboard/db.py"]
    D --> E[("PostgreSQL 16")]

    F["Docker Compose<br/>compose.yaml"] --> G["Database Initialization<br/>final/init_db.py"]
    G --> H{"DATA_MODE"}
    H -->|sample: default| I["Committed CSV Sample<br/>7,645 rows"]
    H -->|full: optional| J["Hacker News APIs<br/>load.py"]
    I --> K["Project 1 Schema<br/>schema.sql"]
    J --> K
    K --> E
    G --> L["Project 3 Indexes<br/>schema-changes.sql"]
    L --> E
```

## Architecture Explanation

**Data storage and schema.** The application uses PostgreSQL 16 with the normalized six-table schema developed in Project 1: `hn_user`, `item`, `story`, `comment`, `poll`, and `poll_option`. The `item` table stores shared information such as identifiers, timestamps, authors, and item types. The subtype tables store type-specific attributes. Authors are represented through `hn_user`, while comments use `parent_id` to identify the items they reply to. This parent relationship is not enforced as a foreign key because the original Hacker News dataset can contain replies whose parents are outside the acquired chronological slice.

**Data loading and reproducibility.** Docker Compose orchestrates PostgreSQL, a database-initialization service, and the Streamlit dashboard. During initial setup, `final/init_db.py` selects the dataset according to `DATA_MODE`. The default `sample` mode loads 7,645 committed rows using `final/load_sample.py` without contacting the Hacker News APIs. The optional `full` mode runs the original `load.py` pipeline, using a soft target of 100,000 combined story and comment records. Both paths create the Project 1 schema and apply the Project 3 indexes. PostgreSQL data is stored in a persistent Docker volume, and an initialization marker prevents repeated loading when the application restarts.

**Dashboard and analytical queries.** The Streamlit application in `final/dashboard/app.py` provides four interactive views: Activity Trends, Top Contributors, Story Engagement, and Discussion Explorer. SQL statements are separated into `final/dashboard/queries.py`, and `final/dashboard/db.py` executes queries through `psycopg`. Activity Trends uses a cumulative `SUM() OVER` window, Top Contributors uses `RANK()`, and Story Engagement uses `CUME_DIST()`, reusing and extending Project 2 queries. User-selected filters and discussion IDs control what appears on screen. The Discussion Explorer sends a parameterized parent-ID lookup to PostgreSQL, and Streamlit displays the returned replies and comment details.

## Project 3: Indexing and Query Performance

The final application includes the two B-tree indexes selected during Project 3:

```sql
CREATE INDEX IF NOT EXISTS idx_comment_parent_id
ON comment (parent_id);

CREATE INDEX IF NOT EXISTS idx_item_created_at
ON item (created_at);

ANALYZE;
```

The `comment.parent_id` index supports the Discussion Explorer's direct-reply lookup:

```sql
SELECT
    c.item_id,
    i.username,
    i.created_at,
    c.text,
    c.parent_id
FROM comment AS c
JOIN item AS i
    ON c.item_id = i.item_id
WHERE c.parent_id = %s
ORDER BY i.created_at, c.item_id;
```

The `item.created_at` index supports selective timestamp range scans, including the Project 3 time-range benchmark. Its greatest benefit is expected for selective predicates; PostgreSQL may choose a sequential scan when a query reads a substantial portion of a small table.

### Project 3 Benchmark Evidence

In the earlier full-data Project 3 experiments, measured execution times included:

| Benchmark | Before indexing | After indexing |
|---|---:|---:|
| `b02` — comments by parent | 90.88 ms | 0.55 ms |
| `b03` — items in a time range | 28.91 ms | 2.27 ms |
| `b08` — stories joined to items | 33.34 ms | 8.94 ms |

These measurements were collected during Project 3 against the larger dataset; they are **not claimed to be timings from the 7,645-row default sample**. The sample database includes the same indexes, but smaller tables may produce different execution plans and timings.

The committed `schema-changes.sql` applies the indexes, while the Project 3 benchmarking materials preserve the experimental evidence and query-plan comparisons. Both indexes were verified in the Docker PostgreSQL database using `pg_indexes`.

## What Did Not Work

The initial application relied on the university-hosted PostgreSQL server, which required GatorVPN access and was unsuitable for independent grading. Moving PostgreSQL into Docker removed this dependency. The first Docker build was also unnecessarily large because local datasets were included in the build context; updating `.dockerignore` reduced the transferred context dramatically. Finally, relying only on the full API-based loader would have required a fresh network download for every grader. A fixed, relationally consistent sample was therefore exported from the working PostgreSQL database and bundled with the repository. The complete loader was retained as an optional mode rather than replaced.

## Limitations and What I Would Change With Another Month

The committed sample covers only a limited portion of Hacker News activity in January 2024, and the dashboard does not support arbitrary full-year analysis in its default mode. The Discussion Explorer follows direct replies one level at a time rather than displaying an entire recursive comment tree. Additionally, some user profiles lack enriched metadata, and the story-percentile chart can appear visually similar across thresholds because it always highlights the highest-scoring stories.

With another month, I would add recursive discussion-tree exploration, expand the temporal coverage of the packaged analytical data, and improve the Story Engagement visualization to make percentile changes clearer. I would also add automated integration tests for clean database initialization, query correctness, and Streamlit interaction behavior.