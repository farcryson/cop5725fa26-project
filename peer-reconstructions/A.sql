-- Peer reconstruction of your ER diagram. Reviewer identity withheld.

-- Comments
-- * did not have data types, so I inferred based on my understanding
-- * certain attributes necessary to establish relationships were missing, so I created them:
    -- item needs an attribute to link itself to an author: added author
    -- comment needed a parent_item_id attribute to link itself to a story or poll, or parent comment
    -- same for poll_option, needed a parent_poll_id fk attribute
-- No clean way to enforce comments are not posted on any item type (poll_option)
-- No clean way to enforce that item objects are not plainly created on their own
-- Consider adding a "type" attribute or enum to item and enforcing that it is story, comment, poll, poll_option
-- Then, you can also enforce that comments are not posted on objects with type poll_option
-- user is a reserved word in sql, renaming to user_acount
-- Added NOT NULL where appropriate
-- Added check for num_comments >= 0 for poll and story

-- Drop tables so script can be easily re-run
DROP TABLE IF EXISTS user_account CASCADE;
DROP TABLE IF EXISTS item CASCADE;
DROP TABLE IF EXISTS story CASCADE;
DROP TABLE IF EXISTS comment CASCADE;
DROP TABLE IF EXISTS poll CASCADE;
DROP TABLE IF EXISTS poll_option CASCADE;


-- user_account table: stores information about a user who creates content
CREATE TABLE IF NOT EXISTS user_account(
    username        TEXT,

    -- No constraints: about could be null, karama could be positive or negative
    about           TEXT,
    karma           INT,

    PRIMARY KEY (username)
);

-- item table: generic item implementation, every story, comment, poll, and poll option is an item
CREATE TABLE IF NOT EXISTS item(
    item_id         INT,
    created_at      TIMESTAMPTZ NOT NULL,
    author          TEXT,

    PRIMARY KEY (item_id),
    FOREIGN KEY (author) REFERENCES user_account(username)
);

-- story table: the primary story being posted
CREATE TABLE IF NOT EXISTS story(
    num_comments    INT,
    points          INT,
    title           TEXT NOT NULL,
    url             TEXT,

    PRIMARY KEY (item_id),
    CHECK (num_comments >= 0)

) INHERITS (item);

-- comment table: comments are posted  on stories or polls. under a story or poll, not both
CREATE TABLE IF NOT EXISTS comment(
    text            TEXT NOT NULL,
    parent_item_id  INT NOT NULL,

    PRIMARY KEY (item_id),
    FOREIGN KEY (parent_item_id) REFERENCES item(item_id)

) INHERITS (item);

-- poll table: a poll is a type of item that has poll_options
CREATE TABLE IF NOT EXISTS poll(
    num_comments    INT,
    points          INT,
    title           TEXT NOT NULL,

    PRIMARY KEY (item_id),
    CHECK (num_comments >= 0)

) INHERITS (item);

-- poll_option table: poll objects contain poll options
CREATE TABLE IF NOT EXISTS poll_option(
    text            TEXT NOT NULL,
    points          INT,
    parent_poll_id  INT NOT NULL,

    PRIMARY KEY (item_id),
    FOREIGN KEY (parent_poll_id) REFERENCES poll(item_id)

) INHERITS (item);