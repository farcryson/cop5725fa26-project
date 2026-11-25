DAILY_COMMENT_ACTIVITY = """
    WITH daily_comment_counts AS (
    SELECT
        DATE_TRUNC(
            'day',
            i.created_at AT TIME ZONE 'UTC'
        ) AS day,
        COUNT(*) AS comment_count
    FROM comment AS c
    JOIN item AS i
        ON c.item_id = i.item_id
    GROUP BY
        DATE_TRUNC(
            'day',
            i.created_at AT TIME ZONE 'UTC'
        )
)
SELECT
    day,
    comment_count,
    SUM(comment_count) OVER (
        ORDER BY day
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_comment_count
FROM daily_comment_counts
ORDER BY day;
"""

DAILY_TOP_COMMENTERS = """
    WITH daily_comment_counts AS (
    SELECT DATE_TRUNC(
            'day',
            i.created_at AT TIME ZONE 'UTC'
        ) AS day,
        i.username AS username,
        COUNT(*) AS user_daily_comment_count
    FROM comment AS c
        JOIN item AS i ON c.item_id = i.item_id
    WHERE i.username IS NOT NULL
    GROUP BY DATE_TRUNC(
            'day',
            i.created_at AT TIME ZONE 'UTC'
        ),
        i.username
),
ranked_commenters AS (
    SELECT day,
        username,
        user_daily_comment_count,
        RANK() OVER (
            PARTITION BY day
            ORDER BY user_daily_comment_count DESC
        ) AS daily_rank
    FROM daily_comment_counts
)
SELECT day,
    username,
    user_daily_comment_count,
    daily_rank
FROM ranked_commenters
WHERE daily_rank < 4
ORDER BY day, daily_rank, username;
"""

STORY_ENGAGEMENT = """
    WITH cumm_dist AS (
    SELECT
        item_id,
        CUME_DIST() OVER (ORDER BY points) AS dist
    FROM story
)

SELECT
    s.item_id,
    s.title,
    s.points,
    cumme.dist
FROM story AS s
JOIN cumm_dist AS cumme ON s.item_id = cumme.item_id
ORDER BY s.points DESC, s.item_id;
"""

DIRECT_REPLIES = """
SELECT
    c.item_id,
    i.username,
    i.created_at,
    c.text,
    c.parent_id
FROM comment AS c
JOIN item AS i
    ON c.item_id = i.item_id
WHERE c.parent_id = %s
ORDER BY i.created_at, c.item_id;
"""