"""
PROTECTING A PAGE
====================
Everything below the login gate is invisible until session_state says
otherwise - the same idea a real multi-page app uses on every page.
Run:  streamlit run 02_protecting_a_page.py
"""

import streamlit as st

from session import require_login

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# --- 1. A fake login toggle, standing in for a real form -----------------

if st.sidebar.button("Log in (demo)"):
    st.session_state.logged_in = True
if st.sidebar.button("Log out (demo)"):
    st.session_state.logged_in = False


# --- 2. The gate - nothing past this point renders for a logged-out user ---

require_login()

st.title("Protected Dashboard")
st.write("If you can see this, session_state.logged_in is True.")
