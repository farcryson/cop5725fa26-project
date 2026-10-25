-- Question: Which days had the largest change in comment volume compared with the previous observed day during 2024?
-- Technique: LAG() over daily comment counts ordered by day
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
        LAG(curr_cnt) OVER (ORDER BY day) AS prev_cnt
    FROM cmt_cnt
)
SELECT
day,
curr_cnt,
prev_cnt,
curr_cnt - prev_cnt AS diff
FROM prev_day_cnt
ORDER BY ABS(curr_cnt - prev_cnt) DESC NULLS LAST
LIMIT 30;