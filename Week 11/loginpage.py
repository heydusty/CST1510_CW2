"""
DUSTY'S IT CONSOLE
====================
All the Week 11 examples combined into one IT app.
Run:  streamlit run it_dashboard.py
"""

import time

import bcrypt
import pandas as pd
import streamlit as st

# Page config must be the very first Streamlit command
st.set_page_config(page_title="Dusty's IT Console")


# ---- Session state ---------------------------------------------------------

if "users" not in st.session_state:
    st.session_state.users = {}          # username -> hashed password

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# ---- Register and log in (Topic 3) -----------------------------------------

def register(username, password):
    if username in st.session_state.users:
        return False
    st.session_state.users[username] = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return True


def login(username, password):
    hashed = st.session_state.users.get(username)
    if hashed is None:
        return False
    return bcrypt.checkpw(password.encode(), hashed)


def require_login():
    """Stop the rest of the page from running unless logged in."""
    if not st.session_state.logged_in:
        st.warning("Please log in to see the IT console.")
        st.stop()


st.title("Dusty's IT Console")

if not st.session_state.logged_in:
    # Inside a form, nothing reruns until the button is pressed
    with st.form("register_form"):
        new_username = st.text_input("Choose a username")
        new_password = st.text_input("Choose a password", type="password")
        register_submitted = st.form_submit_button("Register")

    if register_submitted:
        if register(new_username, new_password):
            st.success(f"Registered {new_username}. You can log in now.")
        else:
            st.error("That username is already taken.")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login_submitted = st.form_submit_button("Log in")

    if login_submitted:
        if login(username, password):
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Incorrect login.")

# Nothing below this line shows until the user is logged in
require_login()


# ---- Sample IT data --------------------------------------------------------

devices = pd.DataFrame({
    "name": ["Router-A", "Switch-1", "AP-Lobby", "Router-B", "Firewall-1"],
    "type": ["router", "switch", "access point", "router", "firewall"],
    "open_issues": [12, 3, 0, 45, 0],
    "status": ["WARNING", "OK", "OK", "CRITICAL", "OK"],
})

traffic = pd.DataFrame({
    "day": pd.date_range("2026-01-01", periods=10),
    "device": ["Router-A", "Router-B"] * 5,
    "traffic_gb": [12, 9, 15, 11, 18, 14, 20, 13, 22, 17],
})


# ---- Sidebar menu (Topic 4) ------------------------------------------------

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select a page",
    ["Home", "Widgets and Reruns", "Device Status", "Device Filtering",
     "Network Traffic", "Server Health", "Deployment"],
)

if st.sidebar.button("Log out"):
    st.session_state.logged_in = False
    st.rerun()


# ---- 1. Home: your first app (Topic 1) -------------------------------------

if page == "Home":
    st.header("Welcome")
    st.write("Hi, I'm Akshat (Dusty), an IT student in Dubai, building my first Streamlit app for CST1510.")
    st.write("My goal is to build simple status pages that show how devices and services are doing at a glance.")

    st.markdown("**Bold**, *italic*, and `code` all work here.")
    st.write({"devices": len(devices), "flagged": len(devices[devices["open_issues"] > 0])})

    st.write("This line...")
    st.write("...comes after the one above, exactly like the code.")


# ---- 2. Widgets and reruns (Topic 1) ---------------------------------------

elif page == "Widgets and Reruns":
    st.header("Widgets and Reruns")

    name = st.text_input("Your name")
    threshold = st.slider("Alert threshold", 0, 100, 50)
    choice = st.selectbox("Device type", ["router", "switch", "access point"])

    st.write(f"Hello {name}, you picked: {choice}")
    st.write(f"Alert threshold is {threshold}")

    if st.button("Scan now"):
        st.write("Scanning the network...")

    # A counter that goes up
    if "scans" not in st.session_state:
        st.session_state.scans = 0
    if st.button("Add one scan"):
        st.session_state.scans += 1
    st.write("Total scans:", st.session_state.scans)

    # A counter that goes down, with its own key
    if "devices_left" not in st.session_state:
        st.session_state.devices_left = 10
    if st.button("Fix one device"):
        st.session_state.devices_left -= 1
    st.write("Devices still to fix:", st.session_state.devices_left)

    # A checkbox
    online = st.checkbox("Device online")
    st.write("Device online:", online)


# ---- 3. Device status: displaying data (Topic 2) ---------------------------

elif page == "Device Status":
    st.header("Device Status")

    st.dataframe(devices)          # interactive, sortable
    st.table(devices.head(2))      # static, simpler

    flagged = len(devices[devices["open_issues"] > 0])
    st.metric("Flagged devices", flagged)

    if flagged == 0:
        st.success("All systems normal")
    else:
        st.warning(f"{flagged} device(s) need attention")


# ---- 4. Device filtering: widgets filter the data (Topic 2) ----------------

elif page == "Device Filtering":
    st.header("Device Filtering")

    # Options come from the data, so they always match what is really there
    options = ["all"] + sorted(devices["type"].unique())
    chosen_type = st.selectbox("Type", options, key="filter_type")
    min_issues = st.slider("Minimum open issues", 0, 50, 0)
    search = st.text_input("Search by name")
    only_flagged = st.checkbox("Show only devices with issues")

    filtered = devices if chosen_type == "all" else devices[devices["type"] == chosen_type]
    filtered = filtered[filtered["open_issues"] >= min_issues]
    filtered = filtered[filtered["name"].str.lower().str.contains(search.lower())]
    if only_flagged:
        filtered = filtered[filtered["open_issues"] > 0]

    st.metric("Matching devices", len(filtered))

    if filtered.empty:
        st.warning("No devices match these filters.")
    else:
        st.dataframe(filtered)


# ---- 5. Network traffic: more widgets and charts (Topic 2) -----------------

elif page == "Network Traffic":
    st.header("Network Traffic")

    names = sorted(traffic["device"].unique())
    chosen = st.multiselect("Devices", names, default=names)
    minimum = st.number_input("Minimum traffic (GB)", min_value=0, value=0, step=1)

    filtered = traffic[traffic["device"].isin(chosen) & (traffic["traffic_gb"] >= minimum)]
    st.metric("Rows shown", len(filtered))

    if filtered.empty:
        st.warning("No rows match these filters.")
    else:
        st.line_chart(filtered.set_index("day")["traffic_gb"])
        st.bar_chart(filtered.groupby("device")["traffic_gb"].sum())
        st.dataframe(filtered, hide_index=True)


# ---- 6. Server health: layout and caching (Topic 4) ------------------------

elif page == "Server Health":
    st.header("Server Health")

    left, right = st.columns(2)
    left.metric("CPU %", 42)
    right.metric("Disk %", 87)

    overview, details = st.tabs(["Overview", "Details"])
    overview.write("2 servers online, 1 disk nearly full.")
    details.write("Server-1: CPU 42%, Disk 87%")

    with st.expander("Advanced options"):
        st.write("Extra settings that most people will not need to see.")

    # Slow the first time only, then the saved result is reused
    @st.cache_data
    def load_server_log(rows):
        time.sleep(1)      # pretend this is a slow download
        return pd.DataFrame({"check": range(1, rows + 1), "result": ["OK"] * rows})

    st.dataframe(load_server_log(5))

    # Two buttons with the same label need different keys
    st.button("Restart", key="restart_server_1")
    st.button("Restart", key="restart_server_2")


# ---- 7. Deployment notes (Topic 4) -----------------------------------------

elif page == "Deployment":
    st.header("Deployment")
    st.write("1. Push the project to GitHub.")
    st.write("2. Add a requirements.txt listing streamlit, pandas and bcrypt.")
    st.write("3. Add .streamlit/secrets.toml and *.db to .gitignore.")
    st.write("4. Connect the repository at share.streamlit.io.")
    st.write("5. Share the public URL with the team.")