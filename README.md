# COP 5725 Fall 2026 Project

## Student

**Name:** Varshith Onteddu  
**Program:** M.S. in Computer Science, University of Florida

## Dataset

**Dataset family:** Hacker News  
**Selected slice:** Hacker News items created during the 2024 calendar year

The dataset includes:

- 297,592 stories
- 3,117,744 comments
- 41 polls
- 540 poll options
- 141,434 distinct known users

The project uses Hacker News data to support analysis of discussion activity, user participation, story popularity, comment activity, and poll behavior.

## Scenario

The database is designed for a moderation and trust-and-safety analysis scenario.

A forum analysis team may want to understand:

- which users contribute the most content,
- which stories attract the most discussion,
- how posting activity changes over time,
- which comments refer to parents outside the selected data slice,
- and how polls and poll options are used.

## Schema

The schema contains six relations:

- `hn_user`
- `item`
- `story`
- `comment`
- `poll`
- `poll_option`

`item` is a common supertype for Hacker News content.

The following relations are subtypes of `item`:

- `story`
- `comment`
- `poll`
- `poll_option`

Subtype membership is enforced using the pair:

```text
(item_id, item_type)
```

Each subtype references the matching row in `item`.

The schema is designed to be at least Third Normal Form (3NF).

Some source relationships may point outside the selected 2024 slice. For this reason, `comment.parent_id` and `poll_option.poll_id` preserve the original Hacker News identifiers but are not enforced as foreign keys.

## Environment Setup

This project uses Python, `uv`, PostgreSQL, `psycopg`, and `requests`.

Install the project dependencies with:

```bash
uv sync
```

Create a `.env` file containing:

```text
DATABASE_URL=postgresql://...
```

An example is provided in:

```text
.env.example
```

The `.env` file itself should not be committed.

## Loading the Database

The PostgreSQL database can be recreated with:

```bash
uv run --env-file .env load.py
```

The loader:

1. runs `schema.sql`,
2. downloads or reuses cached Hacker News source data,
3. normalizes the data,
4. loads users and items,
5. loads stories, comments, polls, and poll options,
6. prints final row counts.

Downloaded source data is cached under:

```text
data/raw/
```

This directory is excluded from Git because the full dataset is large.

## Source Samples

Committed samples are stored under:

```text
data/samples/
```

The sample files are:

```text
stories.csv
comments.csv
polls.csv
poll_options.csv
users.csv
```

Large relations contain up to 1,000 rows. Smaller relations are included in full.

More information about the source data is available in:

```text
data/source.md
```

## Project 1 Queries

Eight stakeholder queries are stored in:

```text
queries/
```

Run all queries and regenerate the result CSV files with:

```bash
uv run --env-file .env run_queries.py
```

The first 100 rows of each query result are saved under:

```text
queries/results/
```

The queries include:

- multi-table joins,
- aggregation with `GROUP BY`,
- temporal analysis,
- `LEFT JOIN`,
- story and comment activity analysis,
- user contribution analysis,
- poll analysis.

## Project 2 - Advanced SQL Analytics

Project 2 adds a set of analytical SQL queries over the 2024 Hacker News dataset using advanced SQL techniques including window functions, ranking, period-over-period analysis, cumulative distributions, CTE pipelines, recursive traversal, deduplication, and alternative query formulations.

The analytics include:

- monthly cumulative comment volume
- top commenters by month
- month-over-month comment changes
- high-engagement story percentiles
- comment-thread depth analysis
- unusually high user activity
- naive vs. window-function performance comparison
- deduplication of repeated story URLs
- poll majority analysis

Run all analytics queries with:

```bash
uv run --env-file .env analytics/run_queries.py
```

Detailed query descriptions, sample results, observations, and the `EXPLAIN ANALYZE` comparison for the naive and window-function implementations are documented in [`analytics/README.md`](analytics/README.md).

## ER Diagram

The final ER diagram is stored as:

```text
er-diagram.png
```

The diagram documents the `Item` supertype, its four subtypes, the user-author relationship, and the source-level parent identifiers used for comments and poll options.

## Schema Review

Peer reconstruction feedback and the resulting design decisions are documented in:

```text
schema.md
```

## AI and Collaboration

All outside assistance, including generative AI usage, is documented in:

```text
COLLABORATORS.md
```

## Project 0 Setup

For Project 0, the project environment was initialized with Python, `uv`, DuckDB, pandas, and optional PostgreSQL support.

The initial setup used:

```bash
uv init
uv add duckdb pandas
uv add requests
uv add --optional postgres "psycopg[binary]"
```

The original Project 0 sample-generation and environment-verification scripts were:

```bash
uv run setup/make_sample.py
uv run setup/verify.py
```

Project 1 now uses PostgreSQL as the primary database system, as described in the Environment Setup and Loading the Database sections above.

## Parquet and CSV

Apache Parquet is a column-oriented binary file format designed for efficient storage and analytical queries. Unlike CSV, which stores data as plain-text rows and is easy for people and many programs to read directly, Parquet stores data in a compressed columnar representation and preserves data types more efficiently.

I would choose Parquet for larger datasets and analytical workloads where storage size and query performance are important. I would choose CSV for smaller datasets when simplicity, readability, and compatibility with many tools are more important.

## Semester Project Plan

I plan to use the 2024 Hacker News dataset throughout the semester to practice relational database design, SQL analysis, and database-backed data exploration.

## Repository Structure

```text
.
├── analytics/
│   ├── README.md
│   ├── run_queries.py
│   ├── a01-running-totals.sql
│   ├── a02-top-n-per-group.sql
│   ├── a03-period-over-period.sql
│   ├── a04-cumulative-distribution.sql
│   ├── a05-recursive-hierarchy.sql
│   ├── a06-cte-pipeline.sql
│   ├── a07a-naive.sql
│   ├── a07b-window.sql
│   ├── a08-deduplication.sql
│   └── a09-poll-majority-options.sql
├── data/
│   ├── samples/
│   └── source.md
├── queries/
│   ├── results/
│   └── 01_...sql through 08_...sql
├── reconstruction-review/
├── schema.sql
├── schema.md
├── load.py
├── run_queries.py
├── make_samples.py
├── er-diagram.png
├── COLLABORATORS.md
├── README.md
└── pyproject.toml
```
