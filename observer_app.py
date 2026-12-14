"""Observer and state feedback activity for ELEC223."""

import streamlit as st

from control_labs.observer import observer_activity

st.set_page_config(page_title="ELEC223 · Observer and state feedback", layout="wide")
observer_activity()
