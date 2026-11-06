# Project 3: Indexing and Query Optimization

## 1. Test Environment

The benchmark used a capped Hacker News dataset loaded by `load.py`. The default cap was `MAX_ROWS=100000`, which acts as a soft target for the combined story and comment load. Polls and poll options are loaded for the full year because they are small.

A fresh load with an empty raw-data cache completed in approximately **436.3 seconds (7.27 minutes)**.

| Table | Rows |
|---|---:|
| `hn_user` | 22,376 |
| `item` | 101,929 |
| `story` | 7,886 |
| `comment` | 93,462 |
| `poll` | 41 |
| `poll_option` | 540 |

The benchmark client ran locally on Windows 11 using Python 3.14.2 and connected over GatorVPN to a university-provided Linux PostgreSQL server. The server ran PostgreSQL 9.6.24 (64-bit) in a KVM virtual machine with 12 virtual CPUs and 62 GiB RAM. The underlying physical storage type was not available.

Important PostgreSQL settings were:

| Setting | Value |
|---|---|
| `shared_buffers` | 128 MB |
| `effective_cache_size` | 4 GB |
| `work_mem` | 4 MB |
| `maintenance_work_mem` | 64 MB |
| `random_page_cost` | 4 |
| `seq_page_cost` | 1 |
| `default_statistics_target` | 100 |
| `max_parallel_workers_per_gather` | 0 |
| `track_io_timing` | off |
| `autovacuum` | on |

The same PostgreSQL server was used for both benchmark phases. The server start timestamp and planner settings were unchanged. Before tuning, the database size was approximately **67 MB**; after tuning it was approximately **71 MB**.

The final indexes added about 4.3 MB:

- `idx_comment_parent_id`: approximately 2,064 kB
- `idx_item_created_at`: approximately 2,248 kB

## 2. Workload Summary

The workload contains eight representative Hacker News queries covering point lookups, range scans, aggregations, and joins.

| Query | Pattern | Purpose |
|---|---|---|
| `b01-lookup-item-by-id` | Point lookup | Retrieve one item by ID |
| `b02-lookup-comments-by-parent` | Point lookup | Retrieve direct comments for one parent |
| `b03-range-items-by-time` | Range | Retrieve items created in a six-hour interval |
| `b04-range-stories-by-points` | Range | Retrieve stories with 100–250 points |
| `b05-agg-comments-by-parent` | Aggregation | Count replies per parent |
| `b06-agg-comments-by-user` | Aggregation/join | Count comments per user |
| `b07-join-comments-parent-items` | Join | Join comments to their parent items |
| `b08-join-stories-items` | Join/range | Retrieve story and item data for a time interval |

These queries represent realistic access patterns for Hacker News data. The workload includes both selective lookups and broad scans so the benchmark can show when an index is useful and when PostgreSQL should continue using sequential scans or hash-based operations.

## 3. Initial Measurements

Before the baseline benchmark, the database statistics were refreshed with `ANALYZE`.

The benchmark executed each query five times. Run 1 is the cold time, and the warm value is the median of runs 2 through 5.

| Query | Initial plan / bottleneck | Cold (ms) | Warm median (ms) |
|---|---|---:|---:|
| B01 | Index Scan using `item_pkey` | 0.23 | 0.05 |
| B02 | Seq Scan on `comment` | 97.21 | 90.88 |
| B03 | Seq Scan on `item` | 48.49 | 28.91 |
| B04 | Seq Scan on small `story` table | 7.86 | 2.52 |
| B05 | Seq Scan → HashAggregate → Sort | 255.89 | 237.96 |
| B06 | Seq Scans → Hash Join → HashAggregate → Sort | 448.53 | 425.31 |
| B07 | Seq Scans → Hash Join | 486.70 | 466.45 |
| B08 | Seq Scan on filtered `item` side → Hash Join | 34.99 | 33.34 |

B01 was already efficient because PostgreSQL used the primary-key index.

B02 was a clear tuning candidate: PostgreSQL scanned all 93,462 comments to return only 419 rows and removed 93,043 rows by filter.

B03 similarly scanned all 101,929 item rows to return 4,036 rows from the six-hour time interval.

B04 was selective but already very fast because the `story` table contained only 7,886 rows.

B05 required processing every comment to aggregate reply counts, so a full-table scan was expected.

B06 and B07 were the slowest queries. Both processed most of their input relations. Their hash joins used two batches and temporary I/O under `work_mem=4MB`, showing memory pressure in addition to the cost of broad scans.

B08 shared the same unindexed timestamp filter as B03 before joining the filtered item rows to `story`.

## 4. Hypotheses and Interventions

### `comment(parent_id)`

B02 uses a selective equality predicate on `comment.parent_id`, which had no secondary index. I expected a B-tree index to remove the full-table scan.

The final schema includes:

```sql
CREATE INDEX IF NOT EXISTS idx_comment_parent_id
ON comment (parent_id);
```

For B02, PostgreSQL changed from a Seq Scan to an Index Scan using `idx_comment_parent_id`. In the official benchmark, the warm median improved from **90.88 ms to 0.55 ms**, approximately **99.4% faster**.

The same index did not fundamentally change B05, which still used `Seq Scan → HashAggregate → Sort` because all comments participate in the aggregation. Its timing improved, but I do not attribute that entire change to the index.

For B07, PostgreSQL changed from a Hash Join over sequential scans to a Merge Join using ordered index scans. One manual run was slower than the baseline, but the repeated official benchmark improved from **466.45 ms to 283.72 ms**. This difference reinforced the value of repeated measurements rather than relying on a single run.

### `item(created_at)`: B-tree vs BRIN

B03 and B08 both use the same six-hour range predicate on `item.created_at`. Because the data is loaded in largely chronological order, I tested both B-tree and BRIN indexes.

With a B-tree, B03 changed to:

`Bitmap Index Scan → Bitmap Heap Scan`

The manual B-tree test took approximately **3.28 ms** for B03 and **14.59 ms** for B08.

I also tested BRIN. PostgreSQL used the BRIN index, but B03 required **256 lossy heap blocks** and removed **28,038 rows by index recheck**. The BRIN test took approximately **16.99 ms** for B03 and **25.41 ms** for B08.

The B-tree was therefore retained:

```sql
CREATE INDEX IF NOT EXISTS idx_item_created_at
ON item (created_at);
```

The BRIN index was rejected because its page-range summaries were too coarse for this relatively small table and narrow time range.

### Experimental `story(points)` index

I tested a B-tree index on `story(points)` for B04. PostgreSQL used it and reduced a manual execution from about 2.52 ms to about 1.27 ms.

Although this was roughly a 2× relative improvement, the absolute benefit was only around one millisecond on a small table. I rejected this index to avoid maintaining an additional index for a negligible workload benefit.

### B06 memory pressure

B06 remained dominated by a full-table join and aggregation. Nearly every row participates, so additional indexes would not significantly reduce the amount of data processed.

The Hash Join still required two batches and temporary I/O with `work_mem=4MB`. I did not change `work_mem` for the final benchmark because the final intervention set focused on reproducible schema changes rather than changing the server execution environment.

## 5. Final Measurements

The final schema contained only:

- `idx_comment_parent_id`
- `idx_item_created_at`

The BRIN and `story(points)` experimental indexes were removed before the official after benchmark.

| Query | Before cold | Before warm | After cold | After warm | Warm change |
|---|---:|---:|---:|---:|---:|
| B01 | 0.23 | 0.05 | 0.12 | 0.05 | 0.0% |
| B02 | 97.21 | 90.88 | 2.23 | 0.55 | **99.4% faster** |
| B03 | 48.49 | 28.91 | 3.12 | 2.27 | **92.1% faster** |
| B04 | 7.86 | 2.52 | 3.13 | 2.53 | 0.4% slower |
| B05 | 255.89 | 237.96 | 203.34 | 171.53 | 27.9% faster |
| B06 | 448.53 | 425.31 | 376.08 | 373.69 | 12.1% faster |
| B07 | 486.70 | 466.45 | 297.63 | 283.72 | 39.2% faster |
| B08 | 34.99 | 33.34 | 9.40 | 8.94 | **73.2% faster** |

The clearest index-driven improvements were B02, B03, and B08.

B01 was already optimized by the primary-key index. B04 remained essentially unchanged because its experimental points index was intentionally removed. B05 and B06 retained broadly the same full-table aggregation and join strategies, so their timing reductions should be interpreted cautiously rather than credited directly to the final indexes.

## 6. What I Would Do Differently at 10× Scale

At approximately ten times the current dataset size, I would reevaluate BRIN for timestamp-heavy access because its compact page-range summaries become more attractive on much larger append-oriented tables. I would also investigate time-based partitioning if most production queries isolate recent periods.

For expensive aggregations such as reply counts or comments per user, I would consider materialized views or periodically refreshed summary tables. I would also benchmark a larger `work_mem` for analytical sessions because B06 and B07 already showed hash batching and temporary I/O at the current scale.

Finally, I would evaluate index choices using production-like query frequencies so index storage and maintenance costs could be weighed against how often each access path is actually used.