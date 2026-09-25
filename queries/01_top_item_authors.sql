-- Question: Which users posted the most items in 2024?
-- Difficulty: medium

SELECT
    u.username AS username,
    COUNT(i.item_id) AS total_items
FROM hn_user AS u
JOIN item AS i
    ON i.username = u.username
GROUP BY u.username
ORDER BY total_items DESC, u.username
LIMIT 100;