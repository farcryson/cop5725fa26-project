# Final Project: Hacker News Analytics Dashboard

An interactive Hacker News analytics dashboard built with **PostgreSQL, Python, Streamlit, and Altair** for exploring discussion activity, user participation, story engagement, and comment relationships.

The Final Project integrates the work completed throughout the semester:

- **Project 1:** Relational schema design, data normalization, and ETL.
- **Project 2:** Advanced SQL analytics using CTEs and window functions.
- **Project 3:** Query optimization using PostgreSQL indexes and execution plans.
- **Final Project:** A reproducible, interactive dashboard with four views.

### Dashboard Features

| View | Description | SQL Technique |
|---|---|---|
| Activity Trends | Daily comment counts, date filtering, and cumulative totals | `SUM() OVER` |
| Top Contributors | Daily rankings of active commenters | `RANK()` |
| Story Engagement | Story popularity and percentile filtering | `CUME_DIST()` |
| Discussion Explorer | Direct comment replies with interactive drilldowns | Parameterized SQL and indexed parent lookup |

### Quick Start

**Prerequisite:** Docker Desktop or Docker Engine with Docker Compose installed and running.

From the repository root:

```bash
docker compose up --build
```

Once initialization completes, open:

**http://localhost:8501**

This single command automatically starts PostgreSQL, creates the Project 1 schema, loads the committed **7,645-row sample**, applies the Project 3 indexes, and launches Streamlit.

The default startup does not require university database credentials, GatorVPN, a separate PostgreSQL installation, or live Hacker News API downloads.

For detailed installation, testing, configuration, and developer instructions, see [Final Project README](final/README.md).

For the architecture diagram, design decisions, and indexing evidence, see [Final Project Architecture](final/architecture.md).

---

# COP 5725 Fall 2026 Project

## Student

**Name:** Varshith Onteddu  
**Program:** M.S. in Computer Science, University of Florida

## Overview

This repository contains the semester database project for COP 5725 using data from Hacker News.

The project has progressed through:

- Relational schema design and ETL.
- SQL querying.
- Advanced analytical SQL.
- Indexing and query optimization.
- Interactive dashboard development and reproducible deployment.

The database supports analysis of discussion activity, user participation, story popularity, comment relationships, and poll behavior.

The Final Project packages these capabilities into a Streamlit dashboard backed by PostgreSQL.

## Scenario

The database is designed for a moderation and trust-and-safety analysis scenario.

Example questions include:

- Which users contribute the most content?
- Which stories attract the most discussion?
- How does posting activity change over time?
- Which comments reference parents outside the loaded slice?
- How are polls and poll options used?
- Which database access patterns benefit from indexes?

The Final Project dashboard focuses on four analytical needs: activity trends, contributor rankings, story engagement, and comment-reply exploration.

## Dataset

**Dataset family:** Hacker News  
**Source period:** 2024  
**Source documentation:** [data/source.md](data/source.md)

The project originally targeted Hacker News content from 2024. For Project 3, the loader was adapted to use a configurable chronological row cap, allowing a fresh database to be reproduced within the required runtime.

The Final Project provides two dataset modes.

### Final Project Default Sample

The default Docker launch uses a fixed, committed sample containing **7,645 rows across six PostgreSQL tables**.

| Table | Sample rows |
|---|---:|
| `hn_user` | 1,861 |
| `item` | 2,892 |
| `story` | 400 |
| `comment` | 1,911 |
| `poll` | 41 |
| `poll_option` | 540 |
| **Total** | **7,645** |

The sample includes story and comment activity from January 1–10, 2024, and preserves the full-year poll and poll-option collections.

It was exported from the working PostgreSQL database using `final/export_sample.py`. The export retains the corresponding parent-table records and authors required by the relational schema.

For the Discussion Explorer demonstration, the sample preserves story `38842975` and its **418 direct replies**.

The committed sample is stored in:

```text
final/sample/
```

It contains six CSV files, one for each relation.

This satisfies the Final Project's requirement to provide a committed sample of no more than 10,000 rows when the full dataset exceeds 100 MB.

### Full Dataset — Project 3 Loader

The original capped loader remains available in `load.py`.

Its default configuration is:

```text
MAX_ROWS=100000
FETCH_USERS=0
```

`MAX_ROWS` is a soft cap over the combined story and comment load. A completed time window may cause the final row count to exceed the target.

Polls and poll options are loaded for the full year because they are comparatively small.

A previous Project 3 fresh load produced:

| Table | Rows |
|---|---:|
| `hn_user` | 22,376 |
| `item` | 101,929 |
| `story` | 7,886 |
| `comment` | 93,462 |
| `poll` | 41 |
| `poll_option` | 540 |

That run completed in approximately **436.3 seconds (7.27 minutes)**.

A separate fresh Docker load during Final Project development produced 101,928 items, including 93,461 comments, and completed in **325.8 seconds (5.43 minutes)**.

These were separate loading runs. Their one-row difference does not affect the committed Final Project sample.

The full loader remains available for larger-scale analysis and reproducing the Project 3 workload. It is not used by the default Final Project startup.

## Schema

The schema contains six relations:

- `hn_user`
- `item`
- `story`
- `comment`
- `poll`
- `poll_option`

`item` is the common supertype for Hacker News content.

The following relations are subtypes of `item`:

- `story`
- `comment`
- `poll`
- `poll_option`

Subtype membership is enforced through the composite pair:

```text
(item_id, item_type)
```

Each subtype references its corresponding `item` row.

The design is at least Third Normal Form (3NF).

Some Hacker News relationships may point outside the loaded chronological slice. Therefore, `comment.parent_id` and `poll_option.poll_id` preserve the original Hacker News identifiers rather than enforcing them as foreign keys.

The ER diagram is stored in:

```text
er-diagram.png
```

Peer schema reconstruction feedback and design decisions are documented in [schema.md](schema.md).

## Environment Setup

### Recommended: Docker

Docker is the recommended way to run the Final Project dashboard.

Dependencies:

- Git.
- Docker Desktop or Docker Engine.
- Docker Compose.

The installation and startup command is provided in the [Quick Start](#quick-start) section.

Docker handles PostgreSQL, database initialization, indexing, and Streamlit automatically. It also preserves PostgreSQL data in a named volume so subsequent launches do not reload the database.

To stop the application, press `Ctrl+C` in the terminal running Docker Compose or run:

```bash
docker compose down
```

Avoid `docker compose down -v` unless you intentionally want to delete the database and cached downloads.

For additional configuration and testing instructions, see [final/README.md](final/README.md).

### Manual Python and PostgreSQL Setup

The original Projects 1–3 scripts can also run outside Docker.

This setup requires an **existing, accessible PostgreSQL server and database**. Running `uv sync` installs the Python dependencies only; it does not install, initialize, or start PostgreSQL.

For a fully automated setup, use Docker.

Manual dependencies include:

- Python 3.11 or newer.
- `uv`.
- PostgreSQL.
- `psycopg`.
- `requests`.

Install the Python dependencies:

```bash
uv sync
```

Create an environment file from the template.

**Bash:**

```bash
cp .env.example .env
```

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Edit `.env` and provide a connection string for an existing PostgreSQL database.

Example:

```text
DATABASE_URL=postgresql://user:password@host:5432/database
MAX_ROWS=100000
FETCH_USERS=0
```

Never commit `.env`.

## Loading the Database

### Default Docker Sample

In the recommended Docker setup, database initialization is handled automatically by:

```text
final/init_db.py
```

The default `sample` mode runs:

```text
final/load_sample.py
```

This importer creates the schema from `schema.sql` and loads the six committed CSV files.

The initialization service then applies `schema-changes.sql`, which creates the Project 3 indexes and runs `ANALYZE`.

A persistent initialization marker prevents repeated loading after successful setup.

### Optional Full-Data Docker Mode

The full-data pipeline can run inside a separate Docker Compose project.

For example, in Windows PowerShell:

```powershell
$env:DATA_MODE="full"
$env:DASHBOARD_PORT="8502"
docker compose -p hn-full up --build
```

This creates an independent PostgreSQL database and runs the existing `load.py`.

The full mode requires internet access to the Hacker News APIs and takes longer than the committed-sample mode.

To clear the PowerShell overrides:

```powershell
Remove-Item Env:DATA_MODE
Remove-Item Env:DASHBOARD_PORT
```

Changing `DATA_MODE` does not automatically replace an initialized database. Use separate Compose project names and volumes when testing different data modes.

### Manual Full-Data Loading

With a separately configured PostgreSQL database, run:

```bash
uv run --env-file .env load.py
```

The loader:

1. Recreates the schema.
2. Downloads or reuses cached Hacker News source data.
3. Normalizes the records.
4. Loads users and common item data.
5. Loads stories, comments, polls, and poll options.
6. Prints table counts and runtime information.

Downloaded data is cached under:

```text
data/raw/
```

This directory is excluded from Git.

### User Profile Enrichment

The default Project 3 load prioritizes reproducibility and loading time.

With `FETCH_USERS=0`, the loader does not make new Firebase user-profile requests. Existing cached profiles are reused when available; otherwise, `about` and `karma` remain `NULL`.

Set:

```text
FETCH_USERS=1
```

to fetch missing Hacker News user profiles during the full-data loading process.

## Final Project: Interactive Dashboard

The dashboard is implemented using Streamlit and Altair.

Its entry point is:

```text
final/dashboard/app.py
```

SQL queries and database access are separated into:

```text
final/dashboard/queries.py
final/dashboard/db.py
```

### View 1: Activity Trends

Displays daily comment counts and cumulative activity.

Features include:

- Interactive date-range filtering.
- Daily comment volume chart.
- Cumulative comment volume chart.
- Total comments and peak-day metrics.
- Expandable SQL result table.

The cumulative chart uses a Project 2 window-function query:

```sql
SUM(comment_count) OVER (
    ORDER BY day
    ROWS BETWEEN UNBOUNDED PRECEDING
             AND CURRENT ROW
)
```

### View 2: Top Contributors

Displays the highest-ranked commenters for a selected day.

Features include:

- Interactive day selector.
- Contributor ranking chart.
- Ranked result table.
- Correct handling of tied ranks.

The query uses the Project 2 `RANK()` window function.

### View 3: Story Engagement

Analyzes story popularity through points and cumulative distributions.

Features include:

- Adjustable percentile threshold.
- Count of stories matching the threshold.
- Chart of high-scoring stories.
- Expandable matching-story results.

The query uses the Project 2 `CUME_DIST()` window function.

### View 4: Discussion Explorer

Allows users to inspect direct replies to a Hacker News item.

Features include:

- Parent-item ID input.
- Direct-reply lookup.
- Comment selection and content inspection.
- Drilldown from a selected comment to its direct replies.

The query uses a parameterized `WHERE c.parent_id = %s` predicate.

This corresponds to the indexed parent-lookup access pattern studied in Project 3.

The committed sample preserves 418 direct replies for story `38842975`, which serves as the default demonstration example.

## Testing the Final Dashboard

### Basic Smoke Test

After starting the application using the Quick Start command, open:

http://localhost:8501

Confirm that all four views appear in the sidebar.

For the committed sample, verify:

| Test | Expected behavior |
|---|---|
| Activity Trends | Data across January 1–10, totaling 1,911 comments |
| Top Contributors | Selecting different dates changes the rankings |
| Story Engagement | Adjusting the percentile changes the matching-story count |
| Discussion Explorer | Parent `38842975` returns 418 direct replies |

### Database Verification

Check the number of items:

```bash
docker compose exec db psql -U hn -d hackernews -c "SELECT COUNT(*) FROM item;"
```

Expected result in sample mode:

```text
2892
```

Verify that both Project 3 indexes exist:

```bash
docker compose exec db psql -U hn -d hackernews -c "SELECT indexname FROM pg_indexes WHERE schemaname = 'public' AND indexname IN ('idx_comment_parent_id', 'idx_item_created_at') ORDER BY indexname;"
```

Expected indexes:

```text
idx_comment_parent_id
idx_item_created_at
```

### Clean-Clone Reproducibility

The Final Project was tested from a separate clean Git checkout using an independent Docker Compose project:

```bash
docker compose -p hn-clean-test up --build
```

The test loaded all six sample tables, applied the Project 3 indexes, and launched all four dashboard views.

The clean-clone test used a separate PostgreSQL volume from the original development environment.

Detailed smoke-test instructions are available in [final/README.md](final/README.md).

## Project 1: Schema Design and SQL ETL

Project 1 introduced the relational schema, loader, ER design, and stakeholder SQL queries.

The original queries are stored under:

```text
queries/
```

Run them with:

```bash
uv run --env-file .env run_queries.py
```

Generated results are stored under:

```text
queries/results/
```

Source samples are stored under:

```text
data/samples/
```

These original Project 1 samples are separate from the validated Final Project sample in `final/sample/`.

## Project 2: Advanced SQL Analytics

Project 2 added analytical SQL techniques including:

- Window functions.
- Ranking.
- Running totals.
- Period-over-period analysis.
- Cumulative distributions.
- CTE pipelines.
- Recursive queries.
- Deduplication.
- Alternative query formulations.

Run the analytics with:

```bash
uv run --env-file .env analytics/run_queries.py
```

Detailed descriptions and observations are available in [analytics/README.md](analytics/README.md).

Three Project 2 queries were adapted for the Final Project dashboard using `SUM() OVER`, `RANK()`, and `CUME_DIST()`.

## Project 3: Indexing and Query Optimization

Project 3 measures PostgreSQL query performance, identifies bottlenecks using `EXPLAIN (ANALYZE, BUFFERS, VERBOSE)`, tests indexing strategies, and compares repeated before-and-after measurements.

The complete analysis is documented in [tuning.md](tuning.md).

### Final Indexes

The final tuning changes add:

```sql
CREATE INDEX IF NOT EXISTS idx_comment_parent_id
ON comment (parent_id);

CREATE INDEX IF NOT EXISTS idx_item_created_at
ON item (created_at);
```

These indexes are also applied automatically during Final Project database initialization.

### Largest Benchmark Improvements

| Query | Before warm median | After warm median |
|---|---:|---:|
| `b02-lookup-comments-by-parent` | 90.88 ms | 0.55 ms |
| `b03-range-items-by-time` | 28.91 ms | 2.27 ms |
| `b08-join-stories-items` | 33.34 ms | 8.94 ms |

These timings were measured using the larger Project 3 dataset, not the smaller Final Project sample.

A BRIN index on `item(created_at)` was also tested. PostgreSQL used it, but the narrow six-hour range caused lossy page-range rechecks, making it slower than the B-tree implementation.

An index on `story(points)` was also tested. Although it reduced query time, the table was already small, and the absolute improvement was too small to justify keeping another index.

### Integration With the Final Project

The Discussion Explorer uses direct-reply lookups on `comment.parent_id`, corresponding to Project 3's indexed parent-lookup workload.

The `idx_comment_parent_id` index is applied to the Docker artifact database.

The `idx_item_created_at` index is also retained for selective timestamp-range queries.

Because the committed sample is smaller than the original Project 3 dataset, PostgreSQL may choose different execution plans and exhibit different timing improvements.

### Reproducing the Project 3 Benchmark

These instructions apply to a **manually configured PostgreSQL database**, separate from the default Docker sample.

Start with an empty PostgreSQL database and configure `.env` using the instructions in Manual Python and PostgreSQL Setup.

Install dependencies:

```bash
uv sync
```

Load the capped dataset:

```bash
uv run --env-file .env load.py
```

Run the baseline benchmark:

```bash
uv run --env-file .env bench/benchmark.py before
```

Apply the tuning changes.

**Bash:**

```bash
set -a
source .env
set +a

psql "$DATABASE_URL" -f schema-changes.sql
```

**Windows PowerShell:**

Assuming `DATABASE_URL` is already set in the PowerShell environment:

```powershell
psql "$env:DATABASE_URL" -f schema-changes.sql
```

The `psql` commands require the PostgreSQL command-line client to be installed and accessible.

Run the tuned benchmark:

```bash
uv run --env-file .env bench/benchmark.py after
```

Generated benchmark results are stored under:

```text
bench/before/
bench/after/
```

To undo the tuning changes in the manually managed benchmark database:

**Bash:**

```bash
psql "$DATABASE_URL" -f schema-changes-undo.sql
```

**PowerShell:**

```powershell
psql "$env:DATABASE_URL" -f schema-changes-undo.sql
```

Do not run the undo script against the Final Project artifact database unless you intentionally want to remove its indexes.

## Final Project Architecture

The application has three primary components:

1. **PostgreSQL:** Stores the Project 1 relational schema and Hacker News records.
2. **Initialization service:** Loads either the committed sample or the optional full dataset, then applies the Project 3 indexes.
3. **Streamlit dashboard:** Executes Project 2-derived SQL queries and presents interactive charts and discussion exploration.

Docker Compose connects the components, manages startup order, and preserves PostgreSQL data in a named volume.

The architecture diagram, design decisions, limitations, and performance integration are documented in [final/architecture.md](final/architecture.md).

## Known Limitations

- The default dataset is a curated sample rather than the complete Hacker News archive.
- Sample activity totals and rankings should not be interpreted as platform-wide statistics.
- Story and comment activity in the default sample focuses on ten days in January 2024.
- The Discussion Explorer supports direct-reply navigation rather than a complete recursive discussion-tree visualization.
- Some user profile metadata is unavailable because Firebase enrichment is disabled by default.
- The Story Engagement bar chart may remain visually similar across percentile thresholds because the highest-scoring stories remain in the displayed top group.
- The optional full-data mode depends on external APIs and may experience network delays.
- Project 3 performance gains are workload-dependent; the smaller sample may not reproduce the same execution plans or speedups.

## Repository Structure

```text
.
├── analytics/
│   ├── README.md
│   ├── run_queries.py
│   └── a01-...sql through a09-...sql
├── bench/
│   ├── benchmark.py
│   ├── environment.sql
│   ├── queries/
│   ├── before/
│   └── after/
├── data/
│   ├── samples/
│   ├── sample.csv
│   └── source.md
├── final/
│   ├── README.md
│   ├── architecture.md
│   ├── script.md
│   ├── dashboard/
│   │   ├── app.py
│   │   ├── db.py
│   │   └── queries.py
│   ├── sample/
│   │   ├── hn_user.csv
│   │   ├── item.csv
│   │   ├── story.csv
│   │   ├── comment.csv
│   │   ├── poll.csv
│   │   └── poll_option.csv
│   ├── init_db.py
│   ├── load_sample.py
│   └── export_sample.py
├── queries/
│   └── results/
├── reconstruction-review/
├── peer-reconstructions/
├── setup/
├── src/
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── schema.sql
├── schema-changes.sql
├── schema-changes-undo.sql
├── schema.md
├── load.py
├── run_queries.py
├── make_samples.py
├── tuning.md
├── er-diagram.png
├── COLLABORATORS.md
├── README.md
├── pyproject.toml
└── uv.lock
```

## Final Project Deliverables

The Final Project submission includes:

- A reproducible Docker and Streamlit application.
- A committed demonstration sample containing 7,645 rows.
- [Final Project onboarding documentation](final/README.md).
- [Architecture and design documentation](final/architecture.md).
- [Eight-minute video script](final/script.md).
- An eight-minute narrated demonstration video submitted separately to Canvas.

The video is not stored in the Git repository.

## AI and Collaboration

Outside assistance, including generative AI usage, is documented in [COLLABORATORS.md](COLLABORATORS.md).