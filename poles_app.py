"""Poles and time response activity for ELEC223."""

import streamlit as st

from control_labs.activities import poles_activity

st.set_page_config(page_title="ELEC223 · Poles and time response", layout="wide")
poles_activity()
