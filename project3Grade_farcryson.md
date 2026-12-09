# Project 3 notes for Varshith Onteddu

These notes list what worked, what cost points, tips that did not cost points, and what to take into the final project.

Graded commit: `v3` at `8f76eb2f27` (2026-11-05 20:28).

## Score

| Area | Points | Out of | How the points were assigned |
|---|---|---|---|
| Workload selection | 10 | 10 |  |
| Baseline measurements | 15 | 15 |  |
| Tuning interventions | 25 | 25 |  |
| Post-tuning measurements | 15 | 15 |  |
| tuning.md narrative | 25 | 25 |  |
| Repo hygiene | 10 | 10 |  |
| Total | 100 | 100 | |

## What worked well

- `bench/queries/` has 8 files (2 lookup, 2 range, 2 agg, 2 join): `b01-lookup-item-by-id`, `b02-lookup-comments-by-parent`, `b03-range-items-by-time`, `b04-range-stories-by-points`, `b05-agg-comments-by-parent`, `b06-agg-comments-by-user`, `b07-join-comments-parent-items`, `b08-join-stories-items`.
- `schema-changes.sql` creates `idx_comment_parent_id`, `idx_item_created_at`.
- Warm medians from the committed summary.csv files improved on b02-lookup-comments-by-parent: warm median 90.88 ms to 0.55 ms (165.2x); b03-range-items-by-time: warm median 28.91 ms to 2.27 ms (12.7x); b08-join-stories-items: warm median 33.34 ms to 8.94 ms (3.7x).
- `tuning.md` is the narrative report. It is the place a reviewer reads hypotheses against the plans in `bench/before/` and `bench/after/`.
- `bench/before/` and `bench/after/` contain environment.txt, timings.csv, summary.csv, and a plan file per query.
- Repository: tag `v3` points at `8f76eb2f27`, `bench/benchmark.py` matches the given script, and `.env` is not committed.

## Tips that did not cost points

- b01-lookup-item-by-id.sql uses SELECT *. Listing the columns keeps the result stable when a table gains a column.

## Next steps, ordered by value

1. Carry the same measure-change-measure loop into the final project: keep EXPLAIN ANALYZE plans next to any schema change.
