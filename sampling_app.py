"""Sampling and the z-plane activity for ELEC223."""

import streamlit as st

from control_labs.activities import sampling_activity

st.set_page_config(page_title="ELEC223 · Sampling and the z-plane", layout="wide")
sampling_activity()
