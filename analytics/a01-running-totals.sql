-- Question: How did cumulative comment volume grow month by month during 2024?
-- Technique: Running total using a window aggregate with an explicit frame
-- Project 2 requirement: running total

WITH monthly_comment_counts AS (
    SELECT
        DATE_TRUNC(
            'month',
            i.created_at AT TIME ZONE 'UTC'
        ) AS month,
        COUNT(*) AS comment_count
    FROM comment AS c
    JOIN item AS i
        ON c.item_id = i.item_id
    GROUP BY
        DATE_TRUNC(
            'month',
            i.created_at AT TIME ZONE 'UTC'
        )
)
SELECT
    month,
    comment_count,
    SUM(comment_count) OVER (
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_comment_count
FROM monthly_comment_counts
ORDER BY month;