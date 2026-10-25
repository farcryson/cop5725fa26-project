-- Question: Which Hacker News polls had an option receive more than 50% of the poll's total points, and what share did that option receive?
-- Technique: Windowed SUM() to compute total poll points, followed by a CTE that calculates each option's share of its poll total
-- Project 2 requirement: own-choice analytical query

WITH total_points AS (
    SELECT p.item_id AS poll,
        p.title AS poll_title,
        po.item_id AS poll_option,
        po.text AS poll_option_name,
        po.points AS points,
        SUM(po.points) OVER (PARTITION BY po.poll_id) AS total_points
    FROM poll p
        JOIN poll_option po ON p.item_id = po.poll_id
),
option_ratio AS (
    SELECT poll,
        poll_title,
        poll_option,
        poll_option_name,
        points,
        total_points,
        (points * 1.0) / NULLIF(total_points, 0) AS ratio
    FROM total_points
    WHERE (points * 1.0) / NULLIF(total_points, 0) > 0.5
)
SELECT poll,
        poll_title,
        poll_option,
        poll_option_name,
        points,
        total_points,
        ratio
FROM option_ratio
ORDER BY ratio DESC;