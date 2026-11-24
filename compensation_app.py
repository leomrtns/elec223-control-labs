"""Margins and compensation activity for ELEC223."""

import streamlit as st

from control_labs.activities import compensation_activity

st.set_page_config(page_title="ELEC223 · Margins and compensation", layout="wide")
compensation_activity()
