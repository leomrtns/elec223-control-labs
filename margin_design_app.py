"""Bode margin design activity for ELEC223."""

import streamlit as st

from control_labs.margin_design import margin_design_activity

st.set_page_config(page_title="ELEC223 · Bode margin design", layout="wide")
margin_design_activity()
