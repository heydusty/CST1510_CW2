# GitHub Repo Monitor

A Streamlit web app for checking the health of a company's open-source projects on GitHub. You can register, log in, search and sort the repositories, see charts on a dashboard, add, edit, and delete records, and ask an AI questions about the data.

**Data:** the public repositories of the [Microsoft GitHub organization](https://github.com/microsoft), downloaded from the [GitHub REST API](https://docs.github.com/en/rest/repos/repos#list-organization-repositories) by `fetch_data.py` and saved as `DATA/raw.csv`. No API key is needed for this.

## Features

- **Register and log in:** passwords are hashed with bcrypt, and the same username can't be used twice.
- **Data page:** search any column, filter by stars with a slider, and sort the table.
- **Dashboard:** group by language or another column, see headline numbers and charts, and see which repos have too many open issues (OK, WARNING, or OVER LIMIT).
- **Manage page:** add, edit, and delete rows in the database.
- **Ask AI:** chat with an AI about the data. It only sees a short summary, not the whole table, and the app still works without an API key.

## Built with

- **Python**, **requests**, and **pandas** for getting and cleaning the data
- **SQLite** for the database
- **bcrypt** for password hashing
- **Streamlit** for the web app
- **Groq** (through the `openai` library) for the AI
- **pytest** for the tests

## How to run it

```
python -m pip install -r requirements.txt
python fetch_data.py        # download the latest data from GitHub
python load_data.py         # put it in the database
streamlit run main.py       # start the app
```

`DATA/raw.csv` is already included, so you can skip `fetch_data.py` if you're offline. If the database is missing, the app loads `raw.csv` by itself when it starts.

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your API key. Never upload that file.

To run the tests:

```
python -m pytest
```

## What's inside

| File | What it does |
|---|---|
| `fetch_data.py` | downloads the repositories from the GitHub API |
| `load_data.py` | loads the data into the database |
| `main.py`, `pages/` | the app pages: Home, Data, Dashboard, Manage, Ask AI |
| `app_model/` | the code for the database, users, data, login, and AI |
| `tests/` | 21 automatic checks that need no internet or API key |

### Classes

| Class | File | What it does |
|---|---|---|
| `DataFetcher` | `app_model/fetcher.py` | gets, cleans, and saves the GitHub data |
| `Repo` | `app_model/repo.py` | one repository, with a status rule (OK / WARNING / OVER LIMIT) |
| `UserManager` | `app_model/users.py` | registers, logs in, and finds users for one database connection |
| `AIAssistant` | `app_model/ai.py` | one chat about the data that remembers its history |

## Security

- Passwords are never stored as plain text, only as bcrypt hashes with a salt.
- Every SQL value goes in with a `?` placeholder, so the app is safe from SQL injection.
- The API key lives only in `.streamlit/secrets.toml`, an environment variable, or the Streamlit Cloud Secrets panel, never in the code.
- The database (`*.db`), `users.txt`, and `secrets.toml` are listed in `.gitignore`, so they never go to GitHub.

## What I built and learned, week by week

| Week | What I built | What I learned |
|---|---|---|
| 8: Pulling Real Data | got data from a web API and saved it as `raw.csv` | calling a web API, status codes, reading JSON, cleaning a table with pandas, basic regex, turning functions into a class |
| 9: Hashing and Auth | register and log in from the terminal | why passwords are hashed, not encrypted; bcrypt; keeping secrets out of code with environment variables and `.gitignore` |
| 10: SQL, Properly | moved the users and data into a SQLite database, and split the code into the `app_model` package | creating tables, inserting, querying, updating, and deleting safely with `?` placeholders; SQL injection; the `with` pattern; migrating data with pandas |
| 11: Streamlit Dashboard | turned the project into a web app with login, Data, Dashboard, and Manage pages | widgets, the rerun model, `st.session_state`, forms, protecting pages with `st.stop()`, layout, caching, and multipage apps |
| 12: Intelligence and Deployment | added the Ask AI page, automatic tests, and this README | storing API keys safely, calling an AI model through Groq, making a feature optional, testing with pytest and fake clients, and deploying |

---

Made by **Dusty** (Akshat Mehrotra) for CST1510.
