"""Bode construction activity for ELEC223."""

import streamlit as st

from control_labs.activities import bode_activity

st.set_page_config(page_title="ELEC223 · Bode construction", layout="wide")
bode_activity()
