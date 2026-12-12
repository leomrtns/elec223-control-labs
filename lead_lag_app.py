"""Lead, lag and PID comparison for ELEC223."""

import streamlit as st

from control_labs.lead_lag import lead_lag_activity

st.set_page_config(page_title="ELEC223 · Lead, lag and PID", layout="wide")
lead_lag_activity()
