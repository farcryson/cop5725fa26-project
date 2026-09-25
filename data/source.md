# Hacker News Dataset Source

## Dataset

**Dataset family:** Hacker News

**Selected slice:** Hacker News items created during the 2024 calendar year.

The Project 1 dataset includes:

- 297,592 stories
- 3,117,744 comments
- 41 polls
- 540 poll options
- 141,434 distinct known users

## Sources

The primary source is the Hacker News Search API provided by Algolia:

https://hn.algolia.com/api

The loader uses the `search_by_date` endpoint:

https://hn.algolia.com/api/v1/search_by_date

Queries are restricted to creation timestamps from January 1, 2024 up to, but not including, January 1, 2025.

Algolia is used to discover and retrieve the 2024 stories, comments, polls, and poll options.

The official Hacker News Firebase API is also used for information not present in the Algolia records.

For poll options, the official item endpoint is used to obtain fields such as:

- text
- score
- owning poll ID

The official Hacker News user endpoint is used where available to retrieve profile metadata such as:

- about
- karma

## User Relation

Users are identified from usernames appearing as authors of items in the selected 2024 slice.

Some items have no author value, such as deleted or removed content. In those cases, `item.username` is `NULL`.

The database contains one `hn_user` row for each distinct known username in the slice.

Where cached Hacker News profile data is available, `about` and `karma` are populated. Otherwise those values are `NULL`.

## Parent Relationships and Slice Boundaries

The database preserves Hacker News source identifiers for parent relationships.

`comment.parent_id` stores the Hacker News ID of the comment's immediate parent.

`poll_option.poll_id` stores the Hacker News ID of the poll associated with that option.

These identifiers are not enforced as foreign keys because the selected dataset is limited to items created during 2024. A 2024 item may reference a parent created before 2024 and therefore outside the selected slice.

## Raw Data and Reproducibility

The loader stores downloaded source data under:

`data/raw/`

This directory is excluded from Git because the complete dataset is large.

When cached files are present, the loader reuses them rather than downloading the same data again.

The full database can be recreated with:

```bash
uv run --env-file .env load.py
```

## Samples

Committed source/relation samples are stored under:

`data/samples/`

The sample files are:

- `stories.csv`
- `comments.csv`
- `polls.csv`
- `poll_options.csv`
- `users.csv`

Large relations contain up to 1,000 sampled rows. Relations with fewer than 1,000 rows are included in full.

## License and Access

Hacker News provides its data publicly through its official read-only API.

The Hacker News posts themselves are user-submitted content, so the MIT license on the API repository should not be interpreted as a blanket license for all user-generated content.

No authentication is required to retrieve the data used for this project.

## Update Frequency

The Hacker News Search service is updated from the official Hacker News data source. The underlying Hacker News API exposes public Hacker News data continuously.

This project uses a fixed historical slice for the 2024 calendar year.