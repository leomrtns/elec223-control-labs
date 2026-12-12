"""Analogue signals, sampling and zero-order hold for ELEC223."""

import streamlit as st

from control_labs.analogue_digital import analogue_digital_activity

st.set_page_config(page_title="ELEC223 · Analogue to digital", layout="wide")
analogue_digital_activity()
