-- Question: Among polls present in the 2024 slice, which had the most options and highest total option points?
-- Difficulty: medium

SELECT
    p.item_id AS poll_id,
    p.title AS poll_title,
    COUNT(po.item_id) AS option_count,
    COALESCE(SUM(po.points), 0) AS total_option_points
FROM poll AS p
LEFT JOIN poll_option AS po
    ON po.poll_id = p.item_id
GROUP BY
    p.item_id,
    p.title
ORDER BY
    option_count DESC,
    total_option_points DESC,
    poll_id
LIMIT 100;