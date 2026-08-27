# Hacker News Dataset Source

## Dataset

**Dataset family:** Hacker News
**Selected slice:** Hacker News stories from 2024

## Source

The data used for this project is retrieved through the Hacker News Search API provided by Algolia:

https://hn.algolia.com/api

The sample is generated using the `search_by_date` endpoint:

https://hn.algolia.com/api/v1/search_by_date

The query is restricted to Hacker News stories whose creation timestamps fall between January 1, 2024 and January 1, 2025.

The reproducible sample can be generated from the repository root with:

```bash
uv run setup/make_sample.py
```

The script requests the data in pages from the API and saves 1,000 returned Hacker News stories to:

```text
data/sample.csv
```

## License and Access

Hacker News provides its data publicly through its official read-only API. The official Hacker News API documentation and sample-code repository is distributed under the MIT License.

The Hacker News posts themselves are user-submitted content, so the MIT license on the API repository should not be interpreted as a blanket license for all user-generated content.

No authentication is required to retrieve the data used for this project.

## Approximate Size

Hacker News contains tens of millions of items across its complete history. This project uses only Hacker News stories from the selected 2024 slice.

For Project 0, the committed sample contains exactly **1,000 rows**.

The API returns records as a single collection of story objects rather than as multiple relational tables, so the Project 0 source can be considered approximately **one logical table** for this sample.

## Update Frequency

The Hacker News Search service is updated in real time from the official Hacker News API. The underlying Hacker News API exposes public Hacker News data in near real time.