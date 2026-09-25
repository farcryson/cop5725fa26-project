-- Question: Which stories had the highest reported comment counts?
-- Difficulty: easy

SELECT
    s.item_id AS story_id,
    s.title AS story_title,
    s.num_comments AS reported_comments,
    s.points AS story_points,
    i.username AS author
FROM story AS s
JOIN item AS i
    ON i.item_id = s.item_id
   AND i.item_type = s.item_type
ORDER BY reported_comments DESC, story_id
LIMIT 100;