# COP 5725 Fall 2026 Project

## Student

**Name:** Varshith Onteddu  
**Program:** M.S. in Computer Science, University of Florida

## Overview

This repository contains the semester database project for COP 5725 using data from Hacker News.

The project has progressed through:

- relational schema design and ETL,
- SQL querying,
- advanced analytical SQL,
- indexing and query optimization.

The database supports analysis of discussion activity, user participation, story popularity, comment relationships, and poll behavior.

## Dataset

**Dataset family:** Hacker News  
**Source period:** 2024

The original project used the full 2024 Hacker News slice. For Project 3, the loader uses a configurable row cap so a fresh database can be reproduced within the required time limit.

The default configuration is:

```text
MAX_ROWS=100000
```

This is a soft cap over the combined story and comment load. Polls and poll options are loaded for the full year because they are comparatively small.

A fresh load with an empty local source cache produced:

| Table | Rows |
|---|---:|
| `hn_user` | 22,376 |
| `item` | 101,929 |
| `story` | 7,886 |
| `comment` | 93,462 |
| `poll` | 41 |
| `poll_option` | 540 |

The fresh capped load completed in approximately **436.3 seconds (7.27 minutes)**.

More information about the source data is available in [`data/source.md`](data/source.md).

## Scenario

The database is designed for a moderation and trust-and-safety analysis scenario.

Example questions include:

- Which users contribute the most content?
- Which stories attract the most discussion?
- How does posting activity change over time?
- Which comments reference parents outside the loaded slice?
- How are polls and poll options used?
- Which database access patterns benefit from indexes?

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

Subtype membership is enforced through:

```text
(item_id, item_type)
```

Each subtype references its corresponding `item` row.

The design is at least Third Normal Form (3NF).

Some Hacker News relationships may point outside the loaded time slice. Therefore, `comment.parent_id` and `poll_option.poll_id` preserve the original Hacker News identifiers rather than enforcing them as foreign keys.

The ER diagram is stored in:

```text
er-diagram.png
```

Peer schema reconstruction feedback and design decisions are documented in [`schema.md`](schema.md).

## Environment Setup

The project uses:

- Python
- `uv`
- PostgreSQL
- `psycopg`
- `requests`

Install the dependencies:

```bash
uv sync
```

Create the environment file:

```bash
cp .env.example .env
```

Then edit `.env` and provide the PostgreSQL connection string.

Example:

```text
DATABASE_URL=postgresql://user:password@host:5432/database
MAX_ROWS=100000
FETCH_USERS=0
```

Never commit `.env`.

## Loading the Database

Load the database with:

```bash
uv run --env-file .env load.py
```

The loader:

1. recreates the schema,
2. downloads or reuses cached Hacker News source data,
3. normalizes the source records,
4. loads users and common item data,
5. loads stories, comments, polls, and poll options,
6. prints table counts and runtime information.

Downloaded data is cached under:

```text
data/raw/
```

This directory is excluded from Git.

### User profile enrichment

The default Project 3 load prioritizes reproducibility and the approximately ten-minute loading limit.

With `FETCH_USERS=0`, the loader does not make new Firebase user-profile requests. Existing cached profiles are reused when available; otherwise `about` and `karma` remain `NULL`.

Set:

```text
FETCH_USERS=1
```

to fetch missing Hacker News user profiles.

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

## Project 2: Advanced SQL Analytics

Project 2 added analytical SQL techniques including:

- window functions,
- ranking,
- running totals,
- period-over-period analysis,
- cumulative distributions,
- CTE pipelines,
- recursive queries,
- deduplication,
- alternative query formulations.

Run the analytics with:

```bash
uv run --env-file .env analytics/run_queries.py
```

Detailed descriptions and observations are available in [`analytics/README.md`](analytics/README.md).

## Project 3: Indexing and Query Optimization

Project 3 measures PostgreSQL query performance, identifies bottlenecks using `EXPLAIN (ANALYZE, BUFFERS, VERBOSE)`, tests indexing strategies, and compares repeated before/after measurements.

The complete analysis is documented in [`tuning.md`](tuning.md).

### Final indexes

The final tuning changes add:

- `idx_comment_parent_id` on `comment(parent_id)`
- `idx_item_created_at` on `item(created_at)`

### Largest benchmark improvements

| Query | Before warm median | After warm median |
|---|---:|---:|
| `b02-lookup-comments-by-parent` | 90.88 ms | 0.55 ms |
| `b03-range-items-by-time` | 28.91 ms | 2.27 ms |
| `b08-join-stories-items` | 33.34 ms | 8.94 ms |

A BRIN index on `item(created_at)` was also tested. PostgreSQL used it, but the narrow six-hour range caused lossy page-range rechecks, making it slower than the B-tree implementation.

An index on `story(points)` was also tested. Although it reduced the query time, the table was already small and the absolute improvement was too small to justify keeping another index.

### Reproducing the Project 3 benchmark

Start from an empty PostgreSQL database.

```bash
cp .env.example .env
```

Edit `.env`, then install dependencies:

```bash
uv sync
```

Load the capped dataset:

```bash
uv run --env-file .env load.py
```

Run the baseline:

```bash
uv run --env-file .env bench/benchmark.py before
```

Export the environment variables for `psql`:

```bash
set -a
source .env
set +a
```

Apply the tuning changes:

```bash
psql "$DATABASE_URL" -f schema-changes.sql
```

Run the tuned benchmark:

```bash
uv run --env-file .env bench/benchmark.py after
```

The generated benchmark results are stored under:

```text
bench/before/
bench/after/
```

To undo the tuning changes:

```bash
psql "$DATABASE_URL" -f schema-changes-undo.sql
```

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
│   └── source.md
├── queries/
│   └── results/
├── reconstruction-review/
├── .env.example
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
└── pyproject.toml
```

## AI and Collaboration

Outside assistance, including generative AI usage, is documented in [`COLLABORATORS.md`](COLLABORATORS.md).