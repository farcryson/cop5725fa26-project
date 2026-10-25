-- Question: Which days had the largest change in comment volume compared with the previous observed day during 2024?
-- Technique: Correlated subquery to retrieve the previous observed day's comment count
-- Project 2 requirement: naive vs window comparison

WITH cmt_cnt AS (
    SELECT DATE_TRUNC(
            'day',
            i.created_at AT TIME ZONE 'UTC'
        ) AS day,
        COUNT(*) AS curr_cnt
    FROM comment c
        JOIN item i ON c.item_id = i.item_id
    GROUP BY DATE_TRUNC(
            'day',
            i.created_at AT TIME ZONE 'UTC'
        )
),
prev_day_cnt AS (
    SELECT day,
        curr_cnt,
        (
            SELECT curr_cnt
            FROM cmt_cnt c2
            WHERE c2.day = c1.day - INTERVAL '1 day'
        ) AS prev_cnt
    FROM cmt_cnt c1
)
SELECT
day,
curr_cnt,
prev_cnt,
curr_cnt - prev_cnt AS diff
FROM prev_day_cnt
ORDER BY ABS(curr_cnt - prev_cnt) DESC NULLS LAST
LIMIT 30;