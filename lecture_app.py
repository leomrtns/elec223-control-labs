"""ELEC223 graphical interpretation activities. Run with streamlit run lecture_app.py."""

import streamlit as st

from control_labs.activities import (bode_activity, compensation_activity, poles_activity,
                                     root_activity, sampling_activity)
from control_labs.pid import pid_activity
from control_labs.state_space import state_space_activity
from control_labs.lead_lag import lead_lag_activity
from control_labs.margin_design import margin_design_activity
from control_labs.analogue_digital import analogue_digital_activity
from control_labs.observer import observer_activity
from control_labs.sampled_feedback import sampled_feedback_activity

st.set_page_config(page_title="ELEC223 · Graphical control", page_icon="📈", layout="wide")
st.sidebar.title("ELEC223 · Graphical control")
activities = {
    "Poles and time response": poles_activity,
    "Root-locus construction": root_activity,
    "Bode construction": bode_activity,
    "Margins and compensation": compensation_activity,
    "Bode margin design": margin_design_activity,
    "Sampling and the z-plane": sampling_activity,
    "Sampled feedback": sampled_feedback_activity,
    "Physical models and PID": pid_activity,
    "State space and hidden modes": state_space_activity,
    "Observer and state feedback": observer_activity,
    "Lead, lag and PID": lead_lag_activity,
    "Analogue to digital": analogue_digital_activity,
}
activity = st.sidebar.radio("Activity", list(activities), key="activity")
st.sidebar.divider()
activities[activity]()
