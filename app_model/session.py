"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)
"""

import streamlit as st


def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""


def log_in(username, role):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    init_session()
    show_menu()
    if not st.session_state["logged_in"]:
        with st.container(border=True):
            st.markdown("### :material/lock: This page is for logged-in users")
            st.write("Log in or create a free account to see the repository data.")
            st.page_link("main.py", label="Go to Log in / Register", icon=":material/login:")
        st.stop()


def show_menu():
    """Our own sidebar menu: a title, a link to every page with an icon, and who is logged in.

    The automatic menu is switched off in .streamlit/config.toml (showSidebarNavigation = false).
    """
    st.sidebar.markdown("## :material/monitoring: Repo Monitor")
    st.sidebar.page_link("main.py", label="Home", icon=":material/home:")
    st.sidebar.page_link("pages/1_Data.py", label="Data", icon=":material/table_chart:")
    st.sidebar.page_link("pages/2_Dashboard.py", label="Dashboard", icon=":material/bar_chart:")
    st.sidebar.page_link("pages/3_Manage.py", label="Manage", icon=":material/edit_note:")
    st.sidebar.page_link("pages/4_Ask_AI.py", label="Ask AI", icon=":material/smart_toy:")
    st.sidebar.divider()
    if st.session_state.get("logged_in"):
        st.sidebar.write(f":material/person: Logged in as **{st.session_state['username']}**")
    else:
        st.sidebar.write(":material/lock: Not logged in")
    st.sidebar.caption("Built by Dusty · CST1510")
