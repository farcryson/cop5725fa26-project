# Project 2 - Advanced SQL Analytics

This directory contains the analytical SQL queries for Project 2. The queries analyze Hacker News activity from the 2024 dataset using window functions, CTEs, ranking, deduplication, recursive traversal, and alternative query formulations.

Each section below documents the analytical question, stakeholder purpose, SQL technique, sample output, and an observation from the actual dataset.

---

## a01-running-totals.sql

### Question

How did cumulative comment volume grow month by month during 2024?

### Purpose

This analysis helps community operations or moderation teams understand how comment workload accumulated throughout the year and whether activity was increasing or decreasing over time.

### Technique

A CTE first aggregates comments by month. A windowed `SUM()` with an explicit frame:

`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`

then computes the cumulative number of comments through each month.

### Sample Result

| Month | Comment Count | Cumulative Comment Count |
|---|---:|---:|
| 2024-01-01 | 329,315 | 329,315 |
| 2024-02-01 | 297,415 | 626,730 |
| 2024-03-01 | 279,819 | 906,549 |
| 2024-04-01 | 271,403 | 1,177,952 |
| 2024-05-01 | 271,127 | 1,449,079 |

### Interesting Result

Comment activity declined overall through much of 2024. January had the highest monthly comment count at 329,315, while November had the lowest at 223,821. By the end of December, the cumulative total reached 3,117,744 comments.

---

## a02-top-n-per-group.sql

### Question

Who were the top 3 most active commenters in each month of 2024?

### Purpose

This analysis can help community managers identify users who consistently contribute unusually large amounts of discussion activity and distinguish sustained contributors from one-month spikes.

### Technique

The query first counts comments by user and month. It then uses `DENSE_RANK()` with:

`PARTITION BY month`

to independently rank users within each month according to their monthly comment count.

### Sample Result

| Month | Username | Monthly Comment Count | Rank |
|---|---|---:|---:|
| 2024-01-01 | pjmlp | 741 | 1 |
| 2024-01-01 | dang | 675 | 2 |
| 2024-01-01 | jacquesm | 668 | 3 |
| 2024-02-01 | dang | 699 | 1 |
| 2024-02-01 | ChrisArchitect | 566 | 2 |

### Interesting Result

`JumpCrisscross` repeatedly appeared among the monthly top three commenters from April through December and ranked first in May, June, July, August, October, and November. This indicates sustained high commenting activity rather than a single isolated spike.

Because `DENSE_RANK()` is used, ties at a rank could cause more than three users to appear for a month.

---

## a03-period-over-period.sql

### Question

How did Hacker News comment volume change from one month to the next during 2024?

### Purpose

Month-over-month change can help moderators or community operations teams identify periods in which discussion activity increased or decreased sharply and adjust expectations for workload.

### Technique

Monthly comment totals are calculated in a CTE. `LAG()` retrieves the previous month's count, after which the query calculates both the absolute and percentage month-over-month change.

### Sample Result

| Month | Comment Count | Previous Month | Absolute Change | Percent Change |
|---|---:|---:|---:|---:|
| 2024-01-01 | 329,315 | NULL | NULL | NULL |
| 2024-02-01 | 297,415 | 329,315 | -31,900 | -9.69% |
| 2024-03-01 | 279,819 | 297,415 | -17,596 | -5.92% |
| 2024-10-01 | 254,712 | 238,668 | +16,044 | +6.72% |
| 2024-11-01 | 223,821 | 254,712 | -30,891 | -12.13% |

### Interesting Result

Monthly comment activity generally declined through 2024. The largest percentage decrease occurred in November, when activity fell by 30,891 comments, or 12.13%, from October. The strongest percentage increase occurred in October, when activity increased by 6.72%.

---

## a04-cumulative-distribution.sql

### Question

Which stories fall within the highest engagement percentile based on points?

### Purpose

This query helps identify unusually high-engagement stories and can support editorial, product, or community analysis of the kinds of submissions that attract exceptional attention.

### Technique

`CUME_DIST()` ranks every story according to its points within the full story population. The query then filters to stories at or above the 95th percentile and returns the 100 highest-point stories from that group.

### Sample Result

| Item ID | Title | Points | Cumulative Distribution |
|---:|---|---:|---:|
| 39865810 | Backdoor in upstream xz/liblzma leading to SSH server compromise | 4,549 | 1.000000 |
| 41002195 | CrowdStrike Update: Windows Bluescreen and Boot Loops | 4,489 | 0.999997 |
| 39386156 | Sora: Creating video from text | 3,647 | 0.999993 |
| 40345775 | GPT-4o | 3,138 | 0.999990 |
| 42443229 | Moon | 3,128 | 0.999987 |

### Interesting Result

The highest-engagement story in the 2024 dataset was the xz/liblzma backdoor story with 4,549 points. Several major security, AI, and technology-platform stories also appeared near the extreme top of the engagement distribution.

The percentile is calculated across all stories before the final top-100 output limit is applied.

---

## a05-recursive-hierarchy.sql

### Question

How are comments distributed across thread depths, and what is the maximum observed depth in the 2024 Hacker News dataset?

### Purpose

Understanding thread depth can help moderators and community designers see whether discussion tends to remain near the top of a conversation or develop into long nested exchanges.

### Technique

A recursive CTE begins with comments whose parent comment is not present in the available dataset and assigns them depth 1. It recursively joins child comments to their parents and increments the depth at each level.

Because the dataset contains only the available 2024 slice, a comment whose parent lies outside that slice is treated as a root of the observed hierarchy.

### Sample Result

| Depth | Comment Count |
|---:|---:|
| 1 | 717,855 |
| 2 | 749,086 |
| 3 | 580,811 |
| 4 | 411,893 |
| 5 | 265,390 |

### Interesting Result

Most observed discussion activity occurred near the top of comment threads. Depth 2 contained the largest number of comments, with 749,086. Counts declined substantially as depth increased, although the deepest observed thread reached depth 52.

This query is included as an own-choice analytical query.

---

## a06-cte-pipeline.sql

### Question

Which users had unusually high daily commenting activity compared with their own typical activity during 2024?

### Purpose

This analysis can support community health or moderation work by identifying unusually large bursts of activity relative to each user's normal behavior.

### Technique

The first CTE computes each user's daily comment count. A second stage uses windowed `SUM()` and `COUNT()` to derive each user's average activity across their other active days.

A day is considered unusual when its comment count is at least 100% greater than the user's average across their other active days.

Users with only one active day have no comparison baseline, so their average is `NULL` and they are retained by the query.

The final output is limited to the 100 highest-volume unusual days.

### Sample Result

| Username | Day | Daily Comments | Average on Other Active Days |
|---|---|---:|---:|
| veesahni | 2024-12-04 | 114 | 3.91 |
| johnnyanmac | 2024-10-31 | 91 | 9.66 |
| appsDev | 2024-10-02 | 89 | 3.00 |
| huntaub | 2024-11-18 | 86 | 7.43 |
| jacquesm | 2024-02-16 | 81 | 22.42 |

### Interesting Result

The largest high-volume unusual day among the returned rows belonged to `veesahni`, who posted 114 comments on December 4 compared with an average of approximately 3.91 comments across their other active days.

Several users showed individual days with activity many times greater than their normal active-day baseline.

An earlier correlated-subquery formulation of this analysis was much slower. Replacing repeated per-row aggregation with windowed `SUM()` and `COUNT()` allowed the comparison baseline to be computed set-wise.

---

## a07a-naive.sql

### Question

Which days had the largest change in comment volume compared with the previous observed day during 2024?

### Purpose

Sudden day-to-day changes can indicate unusual bursts or drops in community activity. The query also provides a workload for comparing a traditional correlated-subquery formulation with a window-function formulation.

### Technique

Comments are first aggregated into daily totals. For each daily row, a correlated subquery searches the aggregated result for the preceding day and retrieves its comment count.

The absolute size of the change is used to rank the largest increases and decreases.

### Sample Result

| Day | Current Count | Previous Count | Difference |
|---|---:|---:|---:|
| 2024-11-06 | 13,462 | 7,093 | +6,369 |
| 2024-01-11 | 14,047 | 9,415 | +4,632 |
| 2024-09-28 | 5,701 | 10,250 | -4,549 |
| 2024-11-07 | 9,381 | 13,462 | -4,081 |
| 2024-01-02 | 10,715 | 6,736 | +3,979 |

### Interesting Result

The largest day-over-day increase occurred on November 6, when comment volume rose by 6,369 comments from 7,093 to 13,462. The largest decline among the returned results occurred on September 28, when activity fell by 4,549 comments.

### EXPLAIN ANALYZE

A representative measured execution time for the naive version was:

**9,798.569 ms (about 9.80 seconds)**

The query first joins and aggregates more than 3.1 million comments into only 366 daily rows. The correlated subquery then repeatedly scans this much smaller daily result.

---

## a07b-window.sql

### Question

Which days had the largest change in comment volume compared with the previous observed day during 2024?

### Purpose

This query answers the same analytical question as `a07a-naive.sql` so that the correlated-subquery and window-function approaches can be compared directly.

### Technique

After comments are aggregated into daily totals, `LAG(curr_cnt) OVER (ORDER BY day)` directly retrieves the previous observed day's count.

The final calculation and ordering are identical to the naive version.

### Sample Result

| Day | Current Count | Previous Count | Difference |
|---|---:|---:|---:|
| 2024-11-06 | 13,462 | 7,093 | +6,369 |
| 2024-01-11 | 14,047 | 9,415 | +4,632 |
| 2024-09-28 | 5,701 | 10,250 | -4,549 |
| 2024-11-07 | 9,381 | 13,462 | -4,081 |
| 2024-01-02 | 10,715 | 6,736 | +3,979 |

The result matched the naive version.

### EXPLAIN ANALYZE

A representative measured execution time for the window-function version was:

**10,503.542 ms (about 10.50 seconds)**

In this run, the naive query was approximately 0.70 seconds, or about 7%, faster than the window-function version.

This does not necessarily indicate that the correlated-subquery approach is generally more efficient. The execution plans show that nearly all of the runtime for both versions was spent in their common first stage: joining the comment and item tables, sorting more than 3.1 million rows, and aggregating them into only 366 daily rows.

After that aggregation, the two alternative techniques operate on only 366 rows. The correlated subquery therefore scans a very small intermediate relation, while the `LAG()` window also processes only 366 rows.

A previous benchmark run showed substantially different total runtimes because the shared aggregation stage varied considerably, suggesting that server or cache conditions affected the measurements. For this dataset and formulation, the difference between the two techniques is small relative to the cost of producing the daily aggregate.

---

## a08-deduplication.sql

### Question

For repeated Hacker News story URLs, which single story should be kept as the representative record for each URL?

### Purpose

Repeated submissions of the same URL can distort content-level analysis if every submission is treated as a distinct article. Selecting one representative submission per repeated URL provides a canonicalized view for later analysis.

### Technique

The first CTE identifies URLs that occur more than once. `ROW_NUMBER()` then partitions stories by URL and orders each group by points descending, with `item_id` ascending as a deterministic tie-breaker.

Only the row with rank 1 is retained for each repeated URL.

The final output is ordered by points and limited to the 100 highest-point representative stories so that the query runner does not print tens of thousands of rows.

### Sample Result

| Item ID | Comments | Points | Title |
|---:|---:|---:|---|
| 41002195 | 3,859 | 4,489 | CrowdStrike Update: Windows Bluescreen and Boot Loops |
| 40906148 | 714 | 2,305 | Reverse engineering Ticketmaster's rotating barcodes |
| 40456834 | 858 | 2,230 | Daylight Computer – New 60fps e-paper tablet |
| 42135520 | 251 | 2,106 | MomBoard: E-ink display for a parent with amnesia |
| 42314547 | 290 | 1,861 | IMG_0001 |

These rows were among the highest-point representatives selected from repeated URLs.

### Interesting Result

Repeated URLs included several very high-engagement submissions. The highest-point representative in the output was the CrowdStrike Windows outage story with 4,489 points and 3,859 comments.

The uncapped query produced a very large result because thousands of URLs were submitted more than once, so the final result was limited to the 100 highest-point representatives while the deduplication itself still operates over the complete repeated-URL set.

---

## a09-poll-majority-options.sql

### Question

Which Hacker News polls had an option receive more than 50% of the poll's total points, and what share did that option receive?

### Purpose

This analysis identifies polls that produced a clear majority rather than a closely divided result. It can help characterize the strength of consensus within Hacker News poll responses.

### Technique

A windowed `SUM()` partitions poll options by their parent poll to calculate the total points awarded in each poll. A second CTE computes each option's fraction of the total and retains only options with a ratio greater than 0.5.

### Sample Result

| Poll | Majority Option | Points | Total Points | Share |
|---|---|---:|---:|---:|
| Poll: Untested Bird Flu Dairy Boycott | No | 12 | 13 | 92.31% |
| Poll: How much do you care about platform interoperability? | Very much | 46 | 56 | 82.14% |
| Poll: Should guidelines be updated to discourage posting 'AI' generated content? | Yes | 6 | 8 | 75.00% |
| Poll: Do You Like Discord? | No — Discord is not great | 9 | 14 | 64.29% |
| Poll: Is Google Your Default Search? | no | 7 | 13 | 53.85% |

### Interesting Result

Eleven polls had an option receive more than half of the poll's total points.

The strongest majority occurred in “Poll: Untested Bird Flu Dairy Boycott,” where “No” received 12 of 13 points, or approximately 92.31%.

At the other end of the returned results, “Poll: Is Google Your Default Search?” had a much narrower majority: “no” received 7 of 13 points, or approximately 53.85%.