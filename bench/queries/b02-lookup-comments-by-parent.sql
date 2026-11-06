-- b02-lookup-comments-by-parent.sql
-- Question: Given a parent item ID, find its direct comments.
-- Pattern: lookup by comment.parent_id


SELECT *
FROM comment
WHERE parent_id = 38842975;