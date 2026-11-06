-- b01-lookup-item-by-id.sql
-- Question: Given a Hacker News item ID, retrieve that item.
-- Pattern: lookup by item.item_id

SELECT *
FROM item
WHERE item_id = 38828561;