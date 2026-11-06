-- b03-range-items-by-time.sql
-- Question: Which Hacker News items were created in a selected time interval?
-- Pattern: range scan on item.created_at

SELECT *
FROM item
WHERE created_at >= '2024-01-09 12:00:00+00'
  AND created_at <  '2024-01-09 18:00:00+00';