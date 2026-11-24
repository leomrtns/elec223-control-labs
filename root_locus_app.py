"""Root locus activity for ELEC223."""

import streamlit as st

from control_labs.activities import root_activity

st.set_page_config(page_title="ELEC223 · Root locus", layout="wide")
root_activity()
