"""
repo.py - CW2: the Repo class. One object is one GitHub repository.
"""


class Repo:
    """One repository, with rules that turn its numbers into a status."""

    def __init__(self, name, open_issues, stars, warning_at=50, limit=100):
        self.name = name
        self.open_issues = open_issues
        self.stars = stars
        self.warning_at = warning_at    # this many open issues or more: WARNING
        self.limit = limit              # this many open issues or more: OVER LIMIT

    def status(self):
        """OK, WARNING or OVER LIMIT, from the number of open issues."""
        if self.open_issues >= self.limit:
            return "OVER LIMIT"
        elif self.open_issues >= self.warning_at:
            return "WARNING"
        else:
            return "OK"

    def is_popular(self, min_stars=1000):
        """True if the repository has at least min_stars stars."""
        return self.stars >= min_stars


def add_status_column(df):
    """Make one Repo object per row and add its status as a new column."""
    df = df.copy()
    statuses = []
    for number, row in df.iterrows():
        repo = Repo(row["name"], row["open_issues"], row["stars"])
        statuses.append(repo.status())
    df["status"] = statuses
    return df
