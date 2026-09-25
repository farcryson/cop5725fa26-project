-- Question: Which users posted the most comments in 2024?
-- Difficulty: medium

SELECT
    u.username AS username,
    COUNT(c.item_id) AS total_comments
FROM hn_user AS u
JOIN item AS i
    ON i.username = u.username
JOIN comment AS c
    ON c.item_id = i.item_id
   AND c.item_type = i.item_type
GROUP BY u.username
ORDER BY total_comments DESC, u.username
LIMIT 100;