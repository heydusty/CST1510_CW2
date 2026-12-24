"""
tests/test_project.py - Week 12 (optional): automatic checks that need no internet and no API key.

Run them from the CST1510_CW2 folder:  python -m pytest
"""

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import add_record, count_records, delete_record, get_all_records, search_records, update_record
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user


def make_db(tmp_path):
    """A fresh, empty database in a temporary folder for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    conn = make_db(tmp_path)
    pd.DataFrame({"name": ["a", "b"], "score": [1.0, 2.0]}).to_sql("records", conn, index=False)
    return conn


# ---- users ---------------------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]


# ---- data ----------------------------------------------------------------------

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3
    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)
    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


# ---- AI (no network: a fake client stands in) -----------------------------------

class FakeClient:
    """Pretends to be the AI client and remembers what it was sent."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"x": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))

    

# ---- my own test (exercise) ------------------------------------------------

def test_short_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "dusty", "short")[0] is False

# ---- CW2 classes -----------------------------------------------------------------

from unittest.mock import MagicMock, patch

from app_model.ai import AIAssistant
from app_model.fetcher import DataFetcher
from app_model.repo import Repo, add_status_column
from app_model.users import UserManager


def test_repo_status_ok():
    assert Repo("a", 10, 0).status() == "OK"


def test_repo_status_exactly_at_warning():          # edge case: >= not >
    assert Repo("a", 50, 0).status() == "WARNING"


def test_repo_status_exactly_at_limit():            # edge case: >= not >
    assert Repo("a", 100, 0).status() == "OVER LIMIT"


def test_repo_is_popular():
    assert Repo("a", 0, 1000).is_popular() is True
    assert Repo("a", 0, 999).is_popular() is False


def test_add_status_column():
    df = pd.DataFrame({"name": ["a", "b"], "open_issues": [5, 150], "stars": [1, 2]})
    assert list(add_status_column(df)["status"]) == ["OK", "OVER LIMIT"]


def test_fetcher_clean_fills_gaps_and_drops_duplicates():
    fetcher = DataFetcher("example")
    fetcher.raw = [
        {"name": "app", "language": None, "stargazers_count": 5, "open_issues_count": 1},
        {"name": "app", "language": "Python", "stargazers_count": 5, "open_issues_count": 1},   # duplicate
        {"language": "Go"},                                                                     # no name
    ]
    df = fetcher.clean()
    assert len(df) == 1
    assert df.iloc[0]["language"] == "Unknown"


def test_fetcher_fetch_without_the_real_network():
    fake_response = MagicMock()
    fake_response.json.side_effect = [[{"name": "one"}, {"name": "two"}], []]   # page 1, then an empty page
    with patch("app_model.fetcher.requests.get", return_value=fake_response) as fake_get:
        assert DataFetcher("example", pages=3).fetch() == 2
    assert fake_get.call_count == 2          # it stopped at the empty page


def test_user_manager_register_and_login(tmp_path):
    users = UserManager(make_db(tmp_path))
    assert users.register("dusty", "longenough1")[0] is True
    assert users.login("dusty", "longenough1")[0] is True
    assert users.count() == 1


def test_ai_assistant_remembers_the_chat():
    assistant = AIAssistant(pd.DataFrame({"x": [1, 2]}), client=FakeClient())
    assert assistant.ask("How many rows?") == "fake answer"
    assert len(assistant.history) == 2
    assistant.clear()
    assert assistant.history == []
