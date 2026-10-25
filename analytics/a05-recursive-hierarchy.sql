-- Question: How are comments distributed across thread depths, and what is the maximum observed depth in the 2024 Hacker News slice?
-- Technique: WITH RECURSIVE to traverse parent-child comment relationships and calculate observed comment depth
-- Project 2 requirement: own-choice analytical query
-- Depth is relative to the available 2024 slice; if a comment's parent comment is outside the slice, that comment is treated as a root of the observed hierarchy.

WITH RECURSIVE comment_depth AS (
  SELECT
    item_id,
    parent_id,
    1 AS depth
  FROM comment AS child
  WHERE NOT EXISTS (
    SELECT 1
    FROM comment AS parent_comment
    WHERE child.parent_id = parent_comment.item_id
  )

  UNION ALL

  SELECT 
    c.item_id,
    c.parent_id,
    p.depth + 1 AS depth
  FROM comment AS c
  JOIN comment_depth AS p ON c.parent_id = p.item_id
)

SELECT
    depth,
    COUNT(*) AS comment_count
FROM comment_depth
GROUP BY depth
ORDER BY depth;