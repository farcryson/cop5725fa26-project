# Schema Review and Design Decisions

## Final Schema Overview

The final schema contains:

- `hn_user`
- `item`
- `story`
- `comment`
- `poll`
- `poll_option`

`item` is the common supertype, with `story`, `comment`, `poll`, and `poll_option` as disjoint subtypes.

The composite foreign key:

```sql
FOREIGN KEY (item_id, item_type)
REFERENCES item(item_id, item_type)
```

ensures that an item stored with one subtype cannot be inserted as a different subtype.

## Peer Reconstruction Review

### Reconstruction A

The first reconstruction used a generic parent item reference for comments and PostgreSQL inheritance for subtype modeling.

The generic parent reference captured the source-level idea that comments refer to another Hacker News item, but it did not restrict the parent to valid comment-parent types.

The use of PostgreSQL `INHERITS` also differed from the intended relational design, which uses explicit subtype tables connected to `item` through primary-key/foreign-key relationships.

### Reconstruction B

The second reconstruction used explicit subtype tables and was closer to the intended relational structure.

However, it represented comment replies using a separate relationship table. That representation could allow one child comment to participate in more than one reply relationship unless additional constraints were added.

## Changes Made After Review

### Comment parent relationship

The original design modeled comment parents using separate story, poll, and comment relationships.

During implementation, this became problematic because the database contains only items created during 2024. A comment created in 2024 may refer to a parent created before 2024.

The final schema therefore stores:

```sql
parent_id BIGINT NOT NULL
```

without a foreign-key constraint.

This preserves the original Hacker News parent identifier while allowing references to items outside the selected temporal slice.

When the parent exists inside the loaded slice, it can still be resolved with a join to `item`.

### Poll option relationship

The same temporal-boundary issue applies to:

```text
poll_option.poll_id
```

The source poll identifier is preserved, but it is not enforced as a foreign key because the referenced poll may lie outside the selected 2024 slice.

### Missing authors

Some source records, such as deleted or removed items, do not contain an author.

For this reason:

```text
item.username
```

is nullable.

When present, it still references:

```text
hn_user(username)
```

### User profile metadata

The username is the stable identifier used for the user entity.

The optional profile attributes:

```text
about
karma
```

are nullable because some Hacker News user profiles were unavailable or were not present in the cached enrichment data.

## Final Design Rationale

The final schema keeps strong foreign-key constraints for relationships that are guaranteed to exist within the loaded database, including subtype membership and known user references.

Source identifiers that may legitimately refer outside the 2024 slice are preserved without forced foreign-key constraints.

This keeps the schema consistent with the selected temporal slice without importing unrelated historical records.