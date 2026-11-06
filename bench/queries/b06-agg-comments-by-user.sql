-- b06-agg-comments-by-user.sql
-- Question: Which users authored the most comments?
-- Pattern: aggregation with join between comment and item

SELECT
    i.username,
    COUNT(c.item_id) AS comments
FROM comment c
JOIN item i
    ON c.item_id = i.item_id
WHERE i.username IS NOT NULL
GROUP BY i.username
ORDER BY comments DESC;