-- Question: How did comment activity vary by month during 2024?
-- Difficulty: medium

SELECT
    DATE_TRUNC(
        'month',
        i.created_at AT TIME ZONE 'UTC'
    ) AS month,
    COUNT(*) AS comment_count
FROM comment AS c
JOIN item AS i
    ON i.item_id = c.item_id
   AND i.item_type = c.item_type
GROUP BY
    DATE_TRUNC(
        'month',
        i.created_at AT TIME ZONE 'UTC'
    )
ORDER BY month;