"""Sampled feedback activity for ELEC223."""

import streamlit as st

from control_labs.sampled_feedback import sampled_feedback_activity

st.set_page_config(page_title="ELEC223 · Sampled feedback", layout="wide")
sampled_feedback_activity()
