# Final Project Video Script — Hacker News Analytics Dashboard

**Course:** COP 5725, Fall 2026  
**Artifact:** Streamlit Analytics Dashboard  
**Target duration:** 8 minutes

## 0:00–1:00 — Scenario and Dataset

**On screen:** Project title, `data/source.md`, one raw Hacker News record, and the six-table overview.

Hello, my project is a Hacker News Analytics Dashboard built with PostgreSQL, Python, Streamlit, and Altair.

My database supports a moderation and trust-and-safety analysis scenario. I wanted to understand how discussion activity changes, which users participate most, which stories attract engagement, and how comments relate to their parent items.

The dataset comes from Hacker News, using the Algolia search API and Hacker News Firebase API.

Hacker News data is publicly accessible through read-only APIs without authentication. The API repository's MIT license should not be interpreted as a blanket license for user-generated posts.

The original project uses data from 2024. For reproducible grading, my final application includes a sample containing 7,645 rows across six tables.

## 1:00–2:30 — Project 1: Schema Design and Loading

**On screen:** `er-diagram.png`, relevant constraints in `schema.sql`, the Project 1 SQL query, and its output.

In Project 1, I designed a normalized relational schema and developed a Python ETL pipeline.

The six tables are `hn_user`, `item`, `story`, `comment`, `poll`, and `poll_option`.

The `item` table acts as a common parent, holding identifiers, timestamps, authors, and content types. Four subtype tables hold their type-specific attributes.

Each subtype references the correct parent record using `item_id` and `item_type`.

All six tables satisfy at least Third Normal Form. Non-key attributes depend on their table's key, and separating shared item information from subtype attributes reduces duplication and update anomalies.

One design decision was to preserve `comment.parent_id` without a foreign-key constraint. Comments can reference parents outside the selected time period, and rejecting them would lose valid source data.

**[Show the Project 1 query ranking stories by reported comments.]**

This query joins `story` with `item` to retrieve story titles, reported comment counts, points, and authors.

In the original 2024 results, the story *Trump wins presidency for second time* ranked first with 9,274 reported comments and 1,796 points.

This demonstrates how the schema connects engagement metrics with common item information.

## 2:30–4:00 — Project 2: Advanced SQL

**On screen:** `final/dashboard/queries.py`, highlighting `DAILY_COMMENT_ACTIVITY` and `DAILY_TOP_COMMENTERS`, followed by their query results.

In Project 2, I developed analytical SQL using common table expressions and window functions.

The first query measures daily comment activity and calculates a cumulative running total.

A common table expression joins `comment` and `item`, groups records by UTC day, and counts the comments.

I then use `SUM() OVER`, ordered by day, to calculate cumulative activity while retaining individual daily results.

**[Show the cumulative SQL expression and result.]**

In the committed sample, the query produces ten daily observations from January first through January tenth, totaling 1,911 comments.

This helps reveal activity patterns and how discussion volume accumulates.

The second query identifies the most active commenters for each day.

**[Show the ranking SQL and result.]**

It groups comments by author and day, then uses `RANK()` with `PARTITION BY day` to rank contributors independently within each day.

Unlike assigning an arbitrary position, `RANK()` allows users with equal comment counts to share the same rank.

These queries show how PostgreSQL performs analytical calculations before the dashboard visualizes the results.

## 4:00–5:30 — Project 3: Indexing and Execution Plans

**On screen:** `bench/queries/`, the recorded before-and-after `EXPLAIN (ANALYZE, BUFFERS)` plans, `tuning.md`, and `schema-changes.sql`.

In Project 3, I analyzed query performance using PostgreSQL execution plans and repeated benchmarks.

One of the largest improvements came from looking up comments by their parent item.

Before indexing, the warm median execution time was 90.88 milliseconds.

I added a B-tree index on `comment.parent_id` to support the equality lookup.

**[Show the recorded before-and-after plans and highlight the actual access paths.]**

After indexing, the warm median fell to 0.55 milliseconds, approximately 165 times faster.

The execution plans show how PostgreSQL changed its access strategy to take advantage of the index.

I also added a B-tree index on `item.created_at` for selective timestamp-range queries.

That benchmark improved from 28.91 milliseconds to 2.27 milliseconds.

These measurements come from the larger Project 3 database, not the smaller dashboard sample. The same indexes are installed automatically in the final application, although query plans and timings can differ with fewer rows.

## 5:30–7:30 — Final Artifact: Interactive Dashboard

**On screen:** Running Streamlit application at `localhost:8501`, with three different interactive views demonstrated.

For the Final Project, I combined the relational schema, analytical SQL, and performance indexes into a Streamlit dashboard.

Docker Compose initializes PostgreSQL, imports the committed sample, applies the indexes, and launches the application using one command.

**[5:45 — Open Activity Trends.]**

Activity Trends shows daily comment counts and cumulative activity.

The cumulative line chart uses the `SUM() OVER` query from Project 2.

**[Change the date range and show the charts and metrics updating.]**

The date filter lets users focus on selected days while examining the underlying activity.

**[6:20 — Switch to Top Contributors.]**

Top Contributors displays the highest-ranked commenters for a selected day.

**[Change the day and show the rankings updating.]**

This view uses the Project 2 `RANK()` query, including its handling of tied contributors.

**[6:50 — Switch to Discussion Explorer.]**

Discussion Explorer uses the Project 3 parent-lookup access pattern.

**[Show parent ID `38842975`, with 418 direct replies. Select a comment and click the drilldown button.]**

Users can inspect individual comments and navigate to their direct replies.

The fourth view, Story Engagement, uses the `CUME_DIST()` window function to explore high-scoring stories by percentile.

Together, these views make the underlying SQL analysis accessible through interactive visualizations and drilldowns.

## 7:30–8:00 — Limitations and Next Steps

**On screen:** `final/architecture.md`, showing limitations and future improvements.

One limitation is that the default sample covers only ten days of story and comment activity, rather than the full year. Its statistics should not be interpreted as platform-wide totals.

The Discussion Explorer also navigates one reply level at a time instead of displaying a complete recursive thread.

With another month, I would expand temporal coverage, add recursive discussion visualization, and develop automated integration tests.

Overall, this project demonstrates how relational modeling, advanced SQL, and indexing can support a reproducible, interactive database application.