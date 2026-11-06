-- b07-join-comments-parent-items.sql
-- Question: What item does each comment directly reply to?
-- Pattern: join on comment.parent_id = item.item_id


SELECT
    c.item_id,
    c.text,
    c.parent_id AS parent,
    i.item_type AS parent_type
FROM comment c
JOIN item i
    ON c.parent_id = i.item_id;