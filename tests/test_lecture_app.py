from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parents[1]
ACTIVITIES = ["Poles and time response", "Root-locus construction", "Bode construction",
              "Margins and compensation", "Sampling and the z-plane", "Physical models and PID",
              "State space and hidden modes", "Lead, lag and PID", "Analogue to digital"]


def app_for(activity):
    app = AppTest.from_file(str(ROOT / "lecture_app.py"), default_timeout=25).run()
    app.radio(key="activity").set_value(activity).run()
    assert not app.exception, [e.value for e in app.exception]
    return app


@pytest.mark.parametrize("activity", ACTIVITIES)
def test_activity_runs(activity):
    app_for(activity)


def test_root_examples_and_zero_gain():
    app = app_for(ACTIVITIES[1])
    for index in range(6):
        app.selectbox[0].set_value(index).run()
        app.slider(key=f"gain_{index}").set_value(0.).run()
        assert not app.exception, [e.value for e in app.exception]
    app.number_input[0].set_value(-3.).run()
    app.number_input[1].set_value(1.).run()
    assert not app.exception


def test_controller_variants_and_unstable_loop():
    app = app_for(ACTIVITIES[3])
    for kind in ["PI", "Lead", "Lag", "Proportional"]:
        app.selectbox[1].set_value(kind).run()
        assert not app.exception, [e.value for e in app.exception]
    app.selectbox[0].set_value("1/[s(s+1)(s+2)] · stability example").run()
    app.toggle[1].set_value(False).run()
    # K=10 lies beyond the Routh stability limit of 6.
    next(w for w in app.number_input if w.label == "Gain K").set_value(10.).run()
    assert not app.exception
    assert any("Unstable" in m.value for m in app.markdown)


def test_pole_boundary_cases():
    app = app_for(ACTIVITIES[0])
    for damping in [0., 1., 2.]:
        app.slider[0].set_value(damping).run()
        assert not app.exception
    app.selectbox[0].set_value("First order").run()
    for a in [-2., 0., 4.]:
        app.slider[0].set_value(a).run()
        assert not app.exception


def test_bode_factors_and_sampling_modes():
    app = app_for(ACTIVITIES[2])
    next(w for w in app.toggle if w.label == "Add a zero").set_value(True).run()
    for widget in app.toggle:
        widget.set_value(True)
    app.run()
    assert not app.exception
    app = app_for(ACTIVITIES[4])
    app.radio[1].set_value("Map a continuous pole").run()
    app.slider[1].set_value(3.).run()
    assert not app.exception


@pytest.mark.parametrize("filename", ["poles_app.py", "compensation_app.py", "sampling_app.py",
                                      "lead_lag_app.py", "analogue_digital_app.py"])
def test_standalone_entry_points(filename):
    app = AppTest.from_file(str(ROOT / filename), default_timeout=25).run()
    assert not app.exception, [e.value for e in app.exception]


def test_same_real_part_comparison_stays_underdamped():
    app = app_for(ACTIVITIES[0])
    app.selectbox[1].set_value("Same real part").run()
    app.slider[0].set_value(0.95).run()
    app.slider[1].set_value(5.).run()
    assert not app.exception, [e.value for e in app.exception]


def test_pid_lecture_configurations_and_unstable_gain():
    app = app_for("Physical models and PID")
    for kind in ["P", "PI", "PD", "PID", "Open loop"]:
        app.selectbox(key="pid_kind").set_value(kind).run()
        assert not app.exception, [e.value for e in app.exception]
    app.selectbox(key="pid_kind").set_value("PI").run()
    app.slider(key="pid_kp_PI").set_value(0.).run()
    app.slider(key="pid_ki_PI").set_value(600.).run()
    assert not app.exception, [e.value for e in app.exception]
    assert any("Unstable" in item.value for item in app.markdown)


def test_state_space_initial_conditions_and_hidden_sensor():
    app = app_for("State space and hidden modes")
    app.slider(key="ss_force").set_value(0.).run()
    app.slider(key="ss_x2_initial").set_value(1.).run()
    app.slider(key="ss_damping").set_value(0.).run()
    assert not app.exception, [e.value for e in app.exception]
    app.selectbox(key="ss_model").set_value("Hidden mode").run()
    app.slider(key="ss_input_coupling").set_value(1.).run()
    app.slider(key="ss_output_coupling").set_value(1.).run()
    app.slider(key="ss_hidden_rate").set_value(-1.).run()
    assert not app.exception, [e.value for e in app.exception]
    assert any("rank" in item.value.lower() and "1/2" in item.value for item in app.markdown)


def test_expanded_bode_controls_include_decade_sweeps():
    app = app_for(ACTIVITIES[2])
    app.slider(key="bode_a").set_value(100.).run()
    app.slider(key="bode_gain").set_value(100.).run()
    app.slider(key="bode_selected").set_value(3.).run()
    assert not app.exception, [e.value for e in app.exception]


def test_compensator_extended_design_frequency_range():
    app = app_for(ACTIVITIES[3])
    app.selectbox(key="comp_kind").set_value("Lead").run()
    app.slider(key="comp_centre").set_value(30.).run()
    app.number_input(key="comp_target").set_value(30.).run()
    assert not app.exception, [e.value for e in app.exception]
