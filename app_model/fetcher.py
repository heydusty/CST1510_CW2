"""
fetcher.py - CW2: the DataFetcher class gets repository data from the GitHub API.

The GitHub API is free and needs no key for public data
(the limit is 60 requests an hour without logging in).
"""

import pandas as pd
import requests


class DataFetcher:
    """Downloads the public repositories of one GitHub organisation, cleans them and saves a CSV."""

    API_URL = "https://api.github.com/orgs/{org}/repos"

    def __init__(self, org, pages=2):
        self.org = org          # for example "microsoft"
        self.pages = pages      # each page holds up to 100 repositories
        self.raw = []           # the records exactly as the API sent them

    def fetch(self):
        """Ask the API for each page of repositories. Returns how many records arrived."""
        self.raw = []
        for page in range(1, self.pages + 1):
            response = requests.get(
                self.API_URL.format(org=self.org),
                params={"per_page": 100, "page": page, "sort": "updated"},
                timeout=10,
            )
            response.raise_for_status()      # stop with a clear error if the API says no
            records = response.json()
            if not records:                  # an empty page means there are no more repositories
                break
            self.raw += records
        return len(self.raw)

    def clean(self):
        """Keep the useful fields, fill gaps, drop bad rows, and return a tidy DataFrame."""
        rows = []
        for record in self.raw:
            rows.append({
                "name": record.get("name"),
                "language": record.get("language") or "Unknown",
                "stars": record.get("stargazers_count", 0),
                "forks": record.get("forks_count", 0),
                "open_issues": record.get("open_issues_count", 0),
                "size_kb": record.get("size", 0),
                "updated": (record.get("updated_at") or "")[:10],
                "archived": "Yes" if record.get("archived") else "No",
            })

        df = pd.DataFrame(rows)
        if df.empty:
            return df
        df = df.dropna(subset=["name"])                 # a repository with no name is useless
        df = df.drop_duplicates(subset=["name"])        # the same repository twice is counted once
        return df

    def save(self, df, path):
        """Write the clean table to a CSV file, creating the folder if needed."""
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
