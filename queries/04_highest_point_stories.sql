-- Question: Which stories received the most points?
-- Difficulty: easy

SELECT
    s.item_id AS story_id,
    s.title AS story_title,
    s.points AS story_points,
    s.num_comments AS reported_comments,
    i.username AS author,
    s.url AS story_url
FROM story AS s
JOIN item AS i
    ON i.item_id = s.item_id
   AND i.item_type = s.item_type
ORDER BY story_points DESC, story_id
LIMIT 100;