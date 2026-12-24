"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.

My question: which language has the most stars, and which repos have too many open issues?
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.repo import add_status_column
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", page_icon=":material/bar_chart:", layout="wide")
require_login()

st.title(":material/bar_chart: Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = [c for c in df.select_dtypes(exclude="number").columns if c != "name"]   # every name is different, so it is no use for grouping
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# exercise: answers "which group has the highest average?"
averages = df.groupby(category)[value].mean()
c4.metric(f"Best {category} for {value}", averages.idxmax())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(averages)

# CW2: one Repo object per row decides OK / WARNING / OVER LIMIT
status_df = add_status_column(df)
st.subheader(":material/traffic: Repo status (from open issues)")
st.metric("Repos over the limit", int((status_df["status"] == "OVER LIMIT").sum()))
st.bar_chart(status_df["status"].value_counts())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))