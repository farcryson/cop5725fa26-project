-- Question: Who were the top 3 most active commenters in each month of 2024?
-- Technique: DENSE_RANK() with PARTITION BY month to rank users by monthly comment count
-- Project 2 requirement: top-N per group

WITH monthly_comment_counts AS (
    SELECT DATE_TRUNC(
            'month',
            i.created_at AT TIME ZONE 'UTC'
        ) AS month,
        i.username AS username,
        COUNT(*) AS user_monthly_comment_count
    FROM comment AS c
        JOIN item AS i ON c.item_id = i.item_id
    WHERE i.username IS NOT NULL
    GROUP BY DATE_TRUNC(
            'month',
            i.created_at AT TIME ZONE 'UTC'
        ),
        i.username
),
ranked_commenters AS (
    SELECT month,
        username,
        user_monthly_comment_count,
        DENSE_RANK() OVER (
            PARTITION BY month
            ORDER BY user_monthly_comment_count DESC
        ) AS monthly_rank
    FROM monthly_comment_counts
)
SELECT month,
    username,
    user_monthly_comment_count,
    monthly_rank
FROM ranked_commenters
WHERE monthly_rank < 4
ORDER BY month, monthly_rank, username;