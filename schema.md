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


| Difference | Reconstruction | Category | Explanation |
|---|---|---|---|
| Subtypes represented using an explicit inheritance / ISA interpretation | A | Diagram ambiguity | The ER diagram showed the Item supertype and its subtypes, but it did not specify exactly which relational mapping strategy should be used. Multiple translations of an ISA hierarchy are possible. |
| Separate `comment_reply` relation | B | My redesign | Reconstruction B followed the earlier diagram, which showed a Comment-Replies relationship. I later removed that relationship from the relational design after considering comments whose parents fall outside the selected 2024 slice. The final schema keeps the source `parent_id` directly in `comment`. |
| `comment_reply` key treated as `(parent, child)` | B | Reviewer misread | The diagram's cardinalities imply that each comment has one parent while a parent may have many replies. A composite key that permits the same child to appear with multiple parents does not match that intended cardinality. |
| Author relationship treated as mandatory | B | My redesign | The earlier diagram could be read as requiring every item to have an author. In the final design, `item.username` is nullable because Hacker News items may not always have a usable user value. |
| Use of `SERIAL` instead of `BIGINT` identifiers | B | My redesign | The final schema uses Hacker News item identifiers directly rather than generating database-local identifiers, so `BIGINT` is more appropriate than `SERIAL`. |
| Use of `VARCHAR(255)` instead of `TEXT` for text fields | B | My redesign | The source does not impose a meaningful 255-character limit for fields such as titles, usernames, or comment text. The final schema therefore uses `TEXT` where a fixed maximum length is not part of the data model. |
| Absence of `item_type` in subtype tables | A / B | My redesign | The final relational design includes `item_type` in each subtype so `(item_id, item_type)` can reference the matching row in `item` and ensure that an item is stored in the correct subtype table. |
| Parent and poll relationships not enforced directly as foreign keys | A / B | My redesign | Some Hacker News comments and poll options may reference parent objects outside the selected 2024 slice. The final design therefore preserves the original source identifiers in `parent_id` and `poll_id` without requiring the referenced object to exist in the loaded database. |

### Final Design Rationale

The review process helped separate ambiguities in the ER diagram from decisions that changed during implementation. The final schema keeps `item` as the common supertype, uses subtype tables for stories, comments, polls, and poll options, and enforces subtype membership through `(item_id, item_type)`.

The diagram was also updated to reflect the final design by removing the earlier explicit `Has` and `Replies` relationships and by documenting the source-level parent identifiers used for comments and poll options.