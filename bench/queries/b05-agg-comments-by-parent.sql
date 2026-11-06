-- b05-agg-comments-by-parent.sql
-- Question: Which parent items received the most direct comments?
-- Pattern: aggregation on comment.parent_id


SELECT
    parent_id,
    COUNT(*) AS replies
FROM comment
GROUP BY parent_id
ORDER BY replies DESC;