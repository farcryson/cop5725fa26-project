import requests
import pandas as pd

BASE_URL = "https://hn.algolia.com/api/v1/search_by_date"

START_2024 = 1704067200
START_2025 = 1735689600

rows = []

page = 0

while len(rows) < 1000:
    params = {
        "tags": "story",
        "numericFilters": f"created_at_i>={START_2024},created_at_i<{START_2025}",
        "hitsPerPage": 100,
        "page": page,
    }

    response = requests.get(BASE_URL, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    hits = data["hits"]

    if not hits:
        break

    rows.extend(hits)
    page += 1

rows = rows[:1000]

df = pd.DataFrame(rows)
df.to_csv("data/sample.csv", index=False)

print(f"Wrote {len(df)} rows to data/sample.csv")