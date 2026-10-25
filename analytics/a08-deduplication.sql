-- Question: For repeated Hacker News story URLs, which single story should be kept as the representative record for each URL?
-- Technique: ROW_NUMBER() partitioned by URL to rank duplicate stories and keep the highest-point representative
-- Project 2 requirement: deduplication by key

WITH repeated_urls AS (
    SELECT url
    FROM story
    WHERE url IS NOT NULL
    GROUP BY url
    HAVING COUNT(*) > 1
),
ranking AS (
    SELECT s.item_id,
        s.num_comments,
        s.points,
        s.title,
        s.url,
    ROW_NUMBER() OVER (PARTITION BY s.url ORDER BY s.points DESC, s.item_id ASC) as rank
    FROM story s
    JOIN repeated_urls ON s.url = repeated_urls.url
)
SELECT item_id, num_comments, points, title, url
FROM ranking
WHERE rank = 1
ORDER BY points DESC, item_id
LIMIT 100;