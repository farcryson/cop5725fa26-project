# COP 5725 Fall 2026 Project

## Student

**Name:** Varshith Onteddu
**Program:** M.S. in Computer Science, University of Florida

## Dataset

**Dataset family:** Hacker News
**Selected slice:** Hacker News stories from 2024

I chose Hacker News data from 2024 because it is a recent complete year and contains discussions about current technology topics such as artificial intelligence, software development, cybersecurity, and startups. I think this dataset will provide enough interesting data for practicing SQL queries and database analysis throughout the semester.

## Local Setup

This project uses Python, `uv`, DuckDB, pandas, and Python's built-in SQLite support.

The project environment was initialized with:

```bash
uv init
uv add duckdb pandas
uv add requests
uv add --optional postgres "psycopg[binary]"
```

The Project 0 sample can be generated with:

```bash
uv run setup/make_sample.py
```

The required environment checks can be run with:

```bash
uv run setup/verify.py
```

PostgreSQL is optional for Project 0 and is not currently required for the base verification.

## Parquet and CSV

Apache Parquet is a column-oriented binary file format designed for efficient storage and analytical queries. Unlike CSV, which stores data as plain-text rows and is easy for people and many programs to read directly, Parquet stores data in a compressed columnar representation and preserves data types more efficiently. I would choose Parquet for larger datasets and analytical workloads where storage size and query performance are important. I would choose CSV for smaller datasets when simplicity, readability, and compatibility with many tools are more important.

## Semester Project Plan

I plan to use the 2024 Hacker News dataset throughout the semester to practice relational database design, SQL analysis, and database-backed data exploration.
