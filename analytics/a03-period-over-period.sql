-- Question: How did monthly comment activity change compared with the previous month during 2024?
-- Technique: LAG() to compare each month's comment count with the previous month
-- Project 2 requirement: period-over-period analysis

WITH monthly_comment_counts AS (
    SELECT DATE_TRUNC(
            'month',
            i.created_at AT TIME ZONE 'UTC'
        ) AS month,
        COUNT(*) AS monthly_comment_count
    FROM comment AS c
        JOIN item AS i ON c.item_id = i.item_id
    GROUP BY DATE_TRUNC(
            'month',
            i.created_at AT TIME ZONE 'UTC'
        )
),
previous_counts AS (
    SELECT
    month,
    monthly_comment_count,
    LAG(monthly_comment_count) OVER(ORDER BY month) AS previous_month
FROM monthly_comment_counts
),
absolute_changes AS (
    SELECT
        month,
        monthly_comment_count,
        previous_month,
        monthly_comment_count - previous_month AS absolute_change
    FROM previous_counts
)

SELECT
    month,
    monthly_comment_count,
    previous_month,
    absolute_change,
    ROUND(
    (absolute_change * 100.0) / previous_month,
    2
) AS percent_change
FROM absolute_changes
ORDER BY month;