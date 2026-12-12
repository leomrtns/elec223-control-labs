"""ELEC223 graphical interpretation activities. Run with streamlit run lecture_app.py."""

import streamlit as st

from control_labs.activities import (bode_activity, compensation_activity, poles_activity,
                                     root_activity, sampling_activity)
from control_labs.pid import pid_activity
from control_labs.state_space import state_space_activity

st.set_page_config(page_title="ELEC223 · Graphical control", page_icon="📈", layout="wide")
st.sidebar.title("ELEC223 · Graphical control")
activities = {
    "Poles and time response": poles_activity,
    "Root-locus construction": root_activity,
    "Bode construction": bode_activity,
    "Margins and compensation": compensation_activity,
    "Sampling and the z-plane": sampling_activity,
    "Physical models and PID": pid_activity,
    "State space and hidden modes": state_space_activity,
}
activity = st.sidebar.radio("Activity", list(activities), key="activity")
st.sidebar.divider()
activities[activity]()
