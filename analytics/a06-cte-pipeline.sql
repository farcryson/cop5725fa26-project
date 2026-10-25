-- Question: Which users had unusually high daily commenting activity compared with their own typical activity during 2024?
-- Technique: Multi-step CTE pipeline to calculate daily comment counts, compute per-user comparison baselines excluding the current day, and filter unusually high activity days
-- Project 2 requirement: multi-step transformation

-- A user-day is considered unusual if its comment count is at least 100% above
-- that user's average across their other active days. Users with only one active
-- day in the 2024 slice are also treated as unusual because no comparison baseline exists.

WITH daily_user_cmt_cnt AS (
    SELECT 
        i.username,
        DATE_TRUNC(
            'day',
            i.created_at AT TIME ZONE 'UTC'
        ) AS day,
        COUNT(*) AS daily_cnt
    FROM comment AS c
        JOIN item AS i ON c.item_id = i.item_id
        AND i.item_type = 'comment'
        WHERE i.username IS NOT NULL
    GROUP BY i.username,
        DATE_TRUNC(
            'day',
            i.created_at AT TIME ZONE 'UTC'
        )
),
avg_cmt_cnt AS (
    SELECT
    username,
    day,
    daily_cnt,
    (((SUM(daily_cnt) OVER (PARTITION BY username)) - daily_cnt) * 1.0) / NULLIF((COUNT(*) OVER (PARTITION BY username)-1), 0) AS avg_activity
    FROM daily_user_cmt_cnt
)

SELECT 
    username,
    day,
    daily_cnt,
    avg_activity
FROM avg_cmt_cnt
WHERE (daily_cnt - avg_activity) / NULLIF(avg_activity, 0) >= 1
   OR avg_activity IS NULL
ORDER BY daily_cnt DESC, username, day
LIMIT 100;