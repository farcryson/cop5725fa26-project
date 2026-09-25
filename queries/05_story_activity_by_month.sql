-- Question: How did story activity vary by month during 2024?
-- Difficulty: medium

SELECT
    DATE_TRUNC(
        'month',
        i.created_at AT TIME ZONE 'UTC'
    ) AS month,
    COUNT(*) AS story_count,
    ROUND(AVG(s.points), 2) AS average_story_points
FROM story AS s
JOIN item AS i
    ON i.item_id = s.item_id
   AND i.item_type = s.item_type
GROUP BY
    DATE_TRUNC(
        'month',
        i.created_at AT TIME ZONE 'UTC'
    )
ORDER BY month;