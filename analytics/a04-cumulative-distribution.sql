-- Question: Which stories fall within the highest engagement percentile based on points?
-- Technique: CUME_DIST() to place stories within the cumulative distribution of story points
-- Project 2 requirement: cumulative distribution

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
WHERE cumme.dist >= 0.95
ORDER BY s.points DESC, s.item_id
LIMIT 100;