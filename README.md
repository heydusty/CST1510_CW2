# CST1510 Data App

A Streamlit web app where you can register, log in, explore a dataset with search, charts, and edits, and ask an AI questions about the data.

**Data:** the "tips" restaurant dataset (244 rows), from https://github.com/mwaskom/seaborn-data/blob/master/tips.csv, saved as `DATA/raw.csv`.

## Features

- **Register and log in:** passwords are hashed with bcrypt, and usernames are checked so the same name can't be used twice.
- **Data page:** search any column, filter `total_bill` with a slider, and sort the table.
- **Dashboard:** choose what to group by and what to measure, then see headline numbers and bar and line charts.
- **Manage page:** add, edit, and delete rows in the database.
- **Ask AI:** chat with an AI about the data. It only sees a short summary, not the whole table, and the app still works without an API key.

## Built with

- **Python** and **pandas** for the data
- **SQLite** for the database
- **bcrypt** for password hashing
- **Streamlit** for the web app
- **Groq** (through the `openai` library) for the AI
- **pytest** for the tests

## How to run it

```
python -m pip install -r requirements.txt
python load_data.py
streamlit run main.py
```

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your API key. Never upload that file.

To run the tests:

```
python -m pytest
```

## What's inside

| File | What it does |
|---|---|
| `load_data.py` | loads the data into the database |
| `main.py`, `pages/` | the app pages: Home, Data, Dashboard, Manage, Ask AI |
| `app_model/` | the code for the database, users, data, login, and AI |
| `tests/` | automatic checks that need no internet or API key |

## Security

- Passwords are never stored as plain text, only as bcrypt hashes.
- Every SQL value goes in with a `?` placeholder, so the app is safe from SQL injection.
- The API key lives only in `.streamlit/secrets.toml` or an environment variable, never in the code.
- The database (`*.db`) and `secrets.toml` are listed in `.gitignore`, so they never go to GitHub.

## What I built and learned, week by week

| Week | What I built | What I learned |
|---|---|---|
| 8: Pulling Real Data | got data from the web and saved it as `raw.csv` | calling a web API, status codes, reading JSON, cleaning a table with pandas, basic regex |
| 9: Hashing and Auth | register and log in from the terminal | why passwords are hashed, not encrypted; bcrypt; keeping secrets out of code with environment variables and `.gitignore` |
| 10: SQL, Properly | moved the users and data into a SQLite database, and split the code into the `app_model` package | creating tables, inserting, querying, updating, and deleting safely with `?` placeholders; SQL injection; the `with` pattern; migrating data with pandas |
| 11: Streamlit Dashboard | turned the project into a web app with login, Data, Dashboard, and Manage pages | widgets, the rerun model, `st.session_state`, forms, protecting pages with `st.stop()`, layout, caching, and multipage apps |
| 12: Intelligence and Deployment | added the Ask AI page, automatic tests, and this README | storing API keys safely, calling an AI model through Groq, making a feature optional, testing with pytest and fake clients, and getting ready to deploy |

---

Made by **Dusty** (Akshat Mehrotra) for CST1510.
