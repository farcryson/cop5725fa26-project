-- Speeds up b02-lookup-comments-by-parent by supporting equality lookups
-- on comment.parent_id.
CREATE INDEX IF NOT EXISTS idx_comment_parent_id
ON comment (parent_id);

-- Speeds up b03-range-items-by-time and b08-join-stories-items
-- by supporting selective range scans on item.created_at.
CREATE INDEX IF NOT EXISTS idx_item_created_at
ON item (created_at);

ANALYZE;