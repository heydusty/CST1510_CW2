"""
main.py - the home page. Register and log in here.

Run it:  streamlit run main.py
"""

from pathlib import Path

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, load_csv
from app_model.repo import add_status_column
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out, show_menu
from app_model.users import UserManager

st.set_page_config(page_title="GitHub Repo Monitor", page_icon=":material/monitoring:", layout="wide")
init_session()
show_menu()

conn = connect_database()
create_user_table(conn)
users = UserManager(conn)

# A fresh copy (for example the deployed app) has no records table yet: load it from raw.csv
try:
    count_records(conn)
except Exception:
    load_csv(conn, Path(__file__).parent / "DATA" / "raw.csv")

st.title(":material/monitoring: GitHub Repo Monitor")
st.caption("Health checks for Microsoft's open-source projects · built by Dusty for CST1510")


def feature_card(column, icon, title, text):
    """One bordered card with an icon, a title and a short description."""
    with column.container(border=True):
        st.markdown(f"#### {icon} {title}")
        st.write(text)


if st.session_state["logged_in"]:
    # ---- logged in: a welcome, headline numbers and quick links ----------------
    st.success(f"Welcome back, {st.session_state['username']}.")

    df = add_status_column(get_all_records(conn))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Repositories", len(df))
    c2.metric("Languages", df["language"].nunique())
    c3.metric("Over the issue limit", int((df["status"] == "OVER LIMIT").sum()))
    c4.metric("Registered users", users.count())

    st.subheader("Where to next?")
    a, b, c, d = st.columns(4)
    with a.container(border=True):
        st.page_link("pages/1_Data.py", label="Data", icon=":material/table_chart:")
        st.caption("Search, filter and sort every repository.")
    with b.container(border=True):
        st.page_link("pages/2_Dashboard.py", label="Dashboard", icon=":material/bar_chart:")
        st.caption("Charts by language and repo status.")
    with c.container(border=True):
        st.page_link("pages/3_Manage.py", label="Manage", icon=":material/edit_note:")
        st.caption("Add, edit and delete records.")
    with d.container(border=True):
        st.page_link("pages/4_Ask_AI.py", label="Ask AI", icon=":material/smart_toy:")
        st.caption("Ask questions about the data.")

    if st.button("Log out", icon=":material/logout:"):
        log_out()
        st.rerun()

else:
    # ---- logged out: what the app does, then the forms -------------------------
    left, right = st.columns([3, 2], gap="large")

    with left:
        st.subheader("Know which projects need attention")
        st.write(
            "This app downloads the public repositories of Microsoft's GitHub organization "
            "and turns them into a dashboard: stars, languages, and which repos have too many "
            "open issues. Log in or register to start."
        )
        a, b = st.columns(2)
        feature_card(a, ":material/table_chart:", "Data", "Search, filter and sort every repository.")
        feature_card(b, ":material/bar_chart:", "Dashboard", "Charts and an OK / WARNING / OVER LIMIT status.")
        c, d = st.columns(2)
        feature_card(c, ":material/edit_note:", "Manage", "Add, edit and delete records safely.")
        feature_card(d, ":material/smart_toy:", "Ask AI", "Ask plain-English questions about the data.")

    with right:
        login_tab, register_tab = st.tabs([":material/login: Log in", ":material/person_add: Register"])

        with login_tab:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in", icon=":material/login:", use_container_width=True)
            if submitted:
                ok, message = users.login(username, password)
                if ok:
                    user = users.get(username)
                    log_in(user[1], user[3])          # the username and role stored in the database
                    st.rerun()
                else:
                    st.error(message)

        with register_tab:
            with st.form("register_form"):
                new_name = st.text_input("Choose a username")
                new_password = st.text_input("Choose a password (8+ characters)", type="password")
                confirm = st.text_input("Confirm password", type="password")
                registered = st.form_submit_button("Register", icon=":material/person_add:", use_container_width=True)
            if registered:
                if new_password != confirm:
                    st.error("The two passwords do not match.")
                else:
                    ok, message = users.register(new_name, new_password)
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)

        st.caption(":material/lock: Passwords are hashed with bcrypt and never stored as plain text.")

conn.close()
