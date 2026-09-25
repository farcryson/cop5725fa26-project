DROP TABLE IF EXISTS poll_option CASCADE;
DROP TABLE IF EXISTS comment CASCADE;
DROP TABLE IF EXISTS poll CASCADE;
DROP TABLE IF EXISTS story CASCADE;
DROP TABLE IF EXISTS item CASCADE;
DROP TABLE IF EXISTS hn_user CASCADE;





-- Hacker News users who authored items
CREATE TABLE hn_user (
  username TEXT PRIMARY KEY,
   about TEXT,
   karma INT
);

-- Common supertype for all Hacker News items in this schema
CREATE TABLE item (
  item_id BIGINT PRIMARY KEY,
  item_type TEXT NOT NULL
  CHECK (item_type IN ('story', 'comment', 'poll', 'poll_option')),
  created_at TIMESTAMPTZ NOT NULL,
  username TEXT REFERENCES hn_user(username),

  UNIQUE(item_id, item_type)
);

-- Hacker News story items
CREATE TABLE story (
  item_id BIGINT PRIMARY KEY,
  item_type TEXT NOT NULL DEFAULT 'story'
  CHECK (item_type = 'story'),
  num_comments INT NOT NULL DEFAULT 0,
  points INT NOT NULL DEFAULT 0,
  title TEXT NOT NULL,
  url TEXT,

  FOREIGN KEY(item_id, item_type) REFERENCES item(item_id, item_type),

  CHECK(num_comments >= 0),
  CHECK(points >= 0)

);

-- Hacker News poll items
CREATE TABLE poll (
  item_id BIGINT PRIMARY KEY,
  item_type TEXT NOT NULL DEFAULT 'poll'
  CHECK (item_type = 'poll'),
  num_comments INT NOT NULL DEFAULT 0,
  points INT NOT NULL DEFAULT 0,
  title TEXT NOT NULL,

  FOREIGN KEY(item_id, item_type) REFERENCES item(item_id, item_type),

  CHECK(num_comments >= 0),
  CHECK(points >= 0)
);


-- Hacker News comment items and their immediate parent
CREATE TABLE comment (
  item_id BIGINT PRIMARY KEY,
  item_type TEXT NOT NULL DEFAULT 'comment'
  CHECK (item_type = 'comment'),
  text TEXT,
  parent_id BIGINT NOT NULL,

  FOREIGN KEY(item_id, item_type) REFERENCES item(item_id, item_type)

);

-- Options belonging to Hacker News polls
CREATE TABLE poll_option (
  item_id BIGINT PRIMARY KEY,
  item_type TEXT NOT NULL DEFAULT 'poll_option'
  CHECK (item_type = 'poll_option'),
  text TEXT NOT NULL,
  points INT NOT NULL DEFAULT 0,
  poll_id BIGINT NOT NULL,

  FOREIGN KEY(item_id, item_type) REFERENCES item(item_id, item_type),

  CHECK(points >= 0)
);