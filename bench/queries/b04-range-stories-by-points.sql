-- b04-range-stories-by-points.sql
-- Question: Which stories have points within a selected range?
-- Pattern: range scan on story.points

SELECT *
FROM story
WHERE points >= 100
  AND points <= 250;