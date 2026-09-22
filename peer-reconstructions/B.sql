-- Peer reconstruction of your ER diagram. Reviewer identity withheld.

--
--  36.sql
--
-- ASSUMPTIONS:
-- - 'user' is an SQL reserved word therefore renamed to 'user_account'
-- - Using TEXT for Text fields ('about', 'text') for variable content.
-- - Using VARCHAR for Short strings ('username', 'title', 'url') with specific lengths
-- - Using INTEGER for Counters ('karma', 'points', 'num_comments')
-- - Using SERIAL for Autoincrementing unique primary identifiers ('item_id') to keep everything distinct
-- - Using TIMESTAMP for Logging('created_at')
--
-- MENTIONED:
-- - The ISA constraint is explicitly marked as "total and disjoint" where every Item is exactly one of Story, Comment, Poll, or PollOption.
-- - A Comment belongs to either a Story or a Poll, but not both.
--
-- To create fresh database
DROP TABLE IF EXISTS comment_reply;
DROP TABLE IF EXISTS poll_option;
DROP TABLE IF EXISTS comment;
DROP TABLE IF EXISTS poll;
DROP TABLE IF EXISTS story;
DROP TABLE IF EXISTS item;
DROP TABLE IF EXISTS user_account;

-- 1. User Table
CREATE TABLE user_account (
    username VARCHAR(100) PRIMARY KEY,
    about TEXT,
    karma INTEGER NOT NULL DEFAULT 0
);

-- 2. Item Table
CREATE TABLE item (
    item_id SERIAL PRIMARY KEY,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    author_username VARCHAR(100) NOT NULL,
    CONSTRAINT fk_item_author FOREIGN KEY (author_username) REFERENCES user_account(username) ON DELETE CASCADE
);

-- 3. Story Table
CREATE TABLE story (
    item_id INTEGER PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    url VARCHAR(512),
    points INTEGER NOT NULL DEFAULT 0,
    num_comments INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT fk_story_item FOREIGN KEY (item_id) REFERENCES item(item_id) ON DELETE CASCADE
);

-- 4. Poll Table
CREATE TABLE poll (
    item_id INTEGER PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    points INTEGER NOT NULL DEFAULT 0,
    num_comments INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT fk_poll_item FOREIGN KEY (item_id) REFERENCES item(item_id) ON DELETE CASCADE
);

-- 5. Comment Table
CREATE TABLE comment (
    item_id INTEGER PRIMARY KEY,
    text TEXT NOT NULL,
    story_id INTEGER,
    poll_id INTEGER,
    CONSTRAINT fk_comment_item FOREIGN KEY (item_id) REFERENCES item(item_id) ON DELETE CASCADE,
    CONSTRAINT fk_comment_story FOREIGN KEY (story_id) REFERENCES story(item_id) ON DELETE SET NULL,
    CONSTRAINT fk_comment_poll FOREIGN KEY (poll_id) REFERENCES poll(item_id) ON DELETE SET NULL,
    CONSTRAINT chk_comment_destination CHECK (
            (story_id IS NOT NULL AND poll_id IS NULL) OR
            (story_id IS NULL AND poll_id IS NOT NULL)
        )
);

-- 6. PollOption Table
CREATE TABLE poll_option (
    item_id INTEGER PRIMARY KEY,
    text TEXT NOT NULL,
    points INTEGER NOT NULL DEFAULT 0,
    poll_id INTEGER NOT NULL,
    CONSTRAINT fk_polloption_item FOREIGN KEY (item_id) REFERENCES item(item_id) ON DELETE CASCADE,
    CONSTRAINT fk_polloption_poll FOREIGN KEY (poll_id) REFERENCES poll(item_id) ON DELETE CASCADE
);

-- 7. CommentReplies Table
CREATE TABLE comment_reply (
    parent_comment_id INTEGER,
    child_comment_id INTEGER,
    PRIMARY KEY (parent_comment_id, child_comment_id),
    CONSTRAINT fk_reply_parent FOREIGN KEY (parent_comment_id) REFERENCES comment(item_id) ON DELETE CASCADE,
    CONSTRAINT fk_reply_child FOREIGN KEY (child_comment_id) REFERENCES comment(item_id) ON DELETE CASCADE
);
