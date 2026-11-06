-- b08-join-stories-items.sql
-- Question: What story-specific and common item information exists for stories in a selected time interval?
-- Pattern: join between story and item with a range filter

SELECT
    s.item_id,
    s.num_comments,
    s.points,
    s.title,
    s.url,
    i.username,
    i.created_at
FROM story s
JOIN item i
    ON s.item_id = i.item_id
WHERE created_at >= '2024-01-09 12:00:00+00'
  AND created_at <  '2024-01-09 18:00:00+00';