-- Question: Which comments reference parent items that are not present in the 2024 slice?
-- Difficulty: medium

SELECT
    c.item_id AS comment_id,
    c.parent_id AS missing_parent_id,
    child.created_at AS comment_created_at,
    child.username AS comment_author
FROM comment AS c
JOIN item AS child
    ON child.item_id = c.item_id
LEFT JOIN item AS parent
    ON parent.item_id = c.parent_id
WHERE parent.item_id IS NULL
ORDER BY comment_id
LIMIT 100;