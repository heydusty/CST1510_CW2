"""
fetch_data.py - get the data: the public repositories of a GitHub organisation.

Run it:  python fetch_data.py
Then:    python load_data.py
"""

from pathlib import Path

import requests

from app_model.fetcher import DataFetcher

ORG = "microsoft"          # change this to any GitHub organisation
OUTPUT = Path(__file__).parent / "DATA" / "raw.csv"


if __name__ == "__main__":
    fetcher = DataFetcher(ORG, pages=2)
    try:
        received = fetcher.fetch()
    except requests.RequestException as error:
        print("Could not get the data from GitHub:", error)
        raise SystemExit(1)

    df = fetcher.clean()
    fetcher.save(df, OUTPUT)
    print(f"Received {received} repositories, saved {len(df)} clean rows to {OUTPUT}")
