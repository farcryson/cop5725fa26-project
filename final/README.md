# Hacker News Analytics Dashboard

## What the artifact does

This project provides an interactive Streamlit dashboard for exploring Hacker News activity using PostgreSQL.

The dashboard integrates work from three earlier database projects:

- **Project 1:** A normalized six-table PostgreSQL schema for users, items, stories, comments, polls, and poll options.
- **Project 2:** Analytical SQL queries using common table expressions and window functions, including `SUM() OVER`, `RANK()`, and `CUME_DIST()`.
- **Project 3:** PostgreSQL B-tree indexes on `comment.parent_id` and `item.created_at` to improve query performance.

The dashboard has four interactive views:

1. **Activity Trends:** Filter daily comment counts by date and examine cumulative activity.
2. **Top Contributors:** Select a day to see its highest-ranked commenters.
3. **Story Engagement:** Filter stories by cumulative points percentile.
4. **Discussion Explorer:** Find comments replying directly to a Hacker News item and navigate into individual comments.

## Installation

### Prerequisites

- Git
- Docker Desktop, or Docker Engine with Docker Compose
- Internet access for downloading Docker images and installing Python dependencies during the initial build

Docker must be running before starting the application.

A separate installation of PostgreSQL, Python, or Streamlit is not required when using Docker.

### Clone the repository

```bash
git clone https://github.com/farcryson/cop5725fa26-project.git
cd cop5725fa26-project
```


## Running the dashboard

From the repository root, run:

```bash
docker compose up --build
```

This single command:

1. Starts a PostgreSQL 16 container.
2. Creates the Project 1 database schema.
3. Imports the committed Hacker News sample.
4. Applies the Project 3 indexes and updates planner statistics.
5. Starts the Streamlit dashboard.

Open:

http://localhost:8501

The default startup requires no university PostgreSQL account, GatorVPN connection, Hacker News API download, or `.env` file.

On subsequent launches, Docker reuses the initialized database through its persistent volume.

To stop the running application, press `Ctrl+C` in the terminal running Docker Compose. To stop detached containers, use:

```bash
docker compose down
```

Do not add `-v` unless you intentionally want to delete the database and cached downloads.

## Dataset and startup modes

### Default sample mode

The committed sample is stored in `final/sample/` and contains **7,645 rows across all six database tables**.

| Table | Rows |
|---|---:|
| `hn_user` | 1,861 |
| `item` | 2,892 |
| `story` | 400 |
| `comment` | 1,911 |
| `poll` | 41 |
| `poll_option` | 540 |
| **Total** | **7,645** |

The sample covers January 1–10, 2024 for story and comment activity and retains the project's poll and poll-option records.

It also preserves story `38842975` and its **418 direct replies** for the Discussion Explorer demonstration.

The sample was exported deterministically from the working PostgreSQL database, rather than created by independently sampling each table. Its related `item` and `hn_user` records are included.

The default sample is smaller than the full dataset. Consequently, its activity totals, contributor rankings, and query execution timings differ from those obtained using the full data.

### Optional full-data mode

The existing `load.py` supports downloading a larger chronological dataset from Hacker News using the Algolia and Firebase APIs.

The default full-data target is:

```text
MAX_ROWS=100000
FETCH_USERS=0
```

`MAX_ROWS` is a soft target for the combined story and comment load. A completed time window can cause the result to exceed the target.

The full-data mode should run against a **separate fresh Docker project**, because a database already initialized in sample mode will not be automatically replaced.

For example, in PowerShell:

```powershell
$env:DATA_MODE="full"
$env:DASHBOARD_PORT="8502"
docker compose -p hn-full up --build
```

The full mode downloads data through the existing loader, creates the same schema, and applies the same indexes.

It requires working internet access and takes longer than sample mode. The full-data pipeline is retained for larger-scale analysis and reproduction of Project 3 evidence.

To return to the default sample mode in that PowerShell session:

```powershell
Remove-Item Env:DATA_MODE
Remove-Item Env:DASHBOARD_PORT
```

Changing `DATA_MODE` does not replace an already initialized database. Use distinct Compose project names and volumes when testing different modes.

## Testing

### Smoke test

Run the application:

```bash
docker compose up --build
```

Open http://localhost:8501 and verify that all four views appear in the sidebar.

Then perform the following checks:

- **Activity Trends:** Confirm that the default sample shows 1,911 comments across January 1–10, 2024. Change the selected date range and confirm that the metric and charts respond.
- **Top Contributors:** Switch between January 5 and January 10. Confirm that usernames, counts, and ranks change.
- **Story Engagement:** Move the percentile slider from 71% to 97%. In the committed sample, the matching-story count changes from 118 to 13.
- **Discussion Explorer:** Search for parent item `38842975`, confirm 418 direct replies, select a comment, and use the drilldown button.

These checks describe the committed sample, not the optional full dataset.

### Check the database tables

```bash
docker compose exec db psql -U hn -d hackernews -c "SELECT COUNT(*) FROM item;"
```

The default sample should report:

```text
2892
```

### Check the Project 3 indexes

```bash
docker compose exec db psql -U hn -d hackernews -c "SELECT indexname FROM pg_indexes WHERE schemaname = 'public' AND indexname IN ('idx_comment_parent_id', 'idx_item_created_at') ORDER BY indexname;"
```

Expected indexes:

```text
idx_comment_parent_id
idx_item_created_at
```

### Check initialization logs

```bash
docker compose logs init
```

For a fresh sample initialization, the logs should show the six imported tables, successful index creation, and:

```text
[INIT] Database setup complete. Mode: sample
```

## Code organization

The most useful starting points for a new engineer are:

| Path | Responsibility |
|---|---|
| `final/dashboard/app.py` | Streamlit interface and interactive views |
| `final/dashboard/queries.py` | SQL used by the dashboard |
| `final/dashboard/db.py` | PostgreSQL query execution |
| `final/init_db.py` | Selects data mode, initializes the database, and applies indexes |
| `final/load_sample.py` | Imports the committed CSV sample |
| `final/export_sample.py` | Exports the sample from an existing database |
| `final/sample/` | Committed demonstration data |
| `load.py` | Existing full-data ingestion pipeline |
| `schema.sql` | Project 1 database schema |
| `schema-changes.sql` | Project 3 performance indexes |
| `compose.yaml` | Docker service orchestration |
| `Dockerfile` | Python application environment |

To add a new dashboard view, start by writing or extending a SQL query in `final/dashboard/queries.py`, then create its corresponding Streamlit rendering function in `final/dashboard/app.py` and add it to sidebar navigation.

## Configuration

The Docker Compose setup uses these environment variables:

| Variable | Purpose | Default |
|---|---|---|
| `DATA_MODE` | Selects `sample` or `full` initialization | `sample` |
| `DASHBOARD_PORT` | Host port for Streamlit | `8501` |
| `MAX_ROWS` | Soft story/comment target for the full loader | `100000` |
| `FETCH_USERS` | Whether the full loader fetches Firebase user profiles | `0` |
| `DATABASE_URL` | PostgreSQL connection string used by Python | Set internally by Compose |

The local Compose database uses demonstration credentials and is intended for local development, not public deployment.

Do not commit personal credentials, production passwords, or `.env` files.

## Known limitations

1. The default dataset is a curated sample rather than the complete Hacker News archive. It does not represent every Hacker News item from 2024.
2. Sample activity totals and contributor rankings reflect the selected records, not the complete platform.
3. The Discussion Explorer displays direct replies, not a complete recursive discussion tree. A comment's parent may be outside the selected dataset.
4. Some user profile fields are null because Firebase profile enrichment is disabled by default.
5. Story Engagement displays the top-scoring stories, so its bar chart can remain similar when different percentile thresholds still include those stories.
6. The dashboard is a local analytical prototype without authentication or multi-user access controls.
7. The optional full-data loader depends on external APIs and can experience network delays or API changes.
8. Index benefits measured in the large Project 3 dataset may not be reproduced at the same magnitude on the smaller sample.

## Further documentation

See `final/architecture.md` for the system diagram, design decisions, and performance integration.

See `final/script.md` for the eight-minute project demonstration script.