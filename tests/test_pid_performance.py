"""PID teaching comparisons and their live performance readouts."""

from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from control_labs.pid import PID_PRESETS, pid_performance, pid_scene, pid_system


def params(kind="PID", **updates):
    kp, ki, kd = PID_PRESETS[kind]
    values = dict(kind=kind, mass=1., damping=10., stiffness=20., kp=kp, ki=ki, kd=kd,
                  horizon=10., comparison=False)
    return {**values, **updates}


def test_lecture_derivative_action_reduces_overshoot_and_settling_and_integral_removes_error():
    results = {}
    for kind in ("P", "PD", "PI", "PID"):
        p = params(kind)
        results[kind] = pid_performance(p, pid_scene(p)[0])[0][2]
    assert results["PD"]["overshoot"] < results["P"]["overshoot"]
    assert results["PD"]["settling_time"] < results["P"]["settling_time"]
    assert results["P"]["steady_state_error"] == pytest.approx(0.0625)
    assert results["PI"]["steady_state_error"] == pytest.approx(0., abs=1e-10)
    assert results["PID"]["steady_state_error"] == pytest.approx(0., abs=1e-10)


@pytest.mark.parametrize("kind,num,den", [
    ("I", [70.], [1., 10., 20., 70.]),
    ("D", [10., 0.], [1., 20., 20.]),
    ("ID", [10., 0., 70.], [1., 20., 20., 70.]),
])
def test_all_term_combinations_use_the_selected_physical_controller(kind, num, den):
    system = pid_system(params(kind))
    np.testing.assert_allclose(system.num[0][0], num)
    np.testing.assert_allclose(system.den[0][0], den)


def test_force_input_has_no_position_tracking_error_and_zero_final_is_not_a_rise():
    p = params("D", overlays=["P"])
    data = pid_performance(p, pid_scene(p)[0])
    assert data[0][2]["steady_state_error"] == 1.
    assert data[0][2]["rise_time"] is None
    force = params("Open loop")
    assert pid_performance(force, pid_scene(force)[0])[0][2]["steady_state_error"] is None


def test_metrics_and_overlays_work_through_real_streamlit_controls():
    app = AppTest.from_file(str(Path(__file__).parents[1]/"lecture_app.py"), default_timeout=30).run()
    app.radio(key="activity").set_value("Physical models and PID").run()
    app.multiselect(key="pid_overlays").set_value(["P", "PD", "PI"]).run()
    assert not app.exception, [e.value for e in app.exception]
    assert [m.label for m in app.metric] == ["Rise time (10–90%)", "Settling time (2%)",
                                           "Overshoot", "Steady-state error"]
    assert app.metric[3].value == "0 m"
    assert len(app.dataframe[0].value) == 4
    for kind in ("I", "D", "ID"):
        app.selectbox(key="pid_kind").set_value(kind).run()
        assert not app.exception, [e.value for e in app.exception]
    app.selectbox(key="pid_kind").set_value("PI").run()
    app.slider(key="pid_kp_PI").set_value(0.).run()
    app.slider(key="pid_ki_PI").set_value(600.).run()
    assert not app.exception
    assert app.metric[3].value == "Undefined"
    assert "Unstable" in app.dataframe[0].value.iloc[0]["Stability"]


def test_pid_metrics_are_present_in_exported_scene_labels():
    figures = pid_scene(params())
    labels = " ".join(annotation.text for annotation in figures[1].layout.annotations)
    for text in ("Rise 10–90%:", "Settle 2%:", "Overshoot:", "Final error:"):
        assert text in labels
    assert figures[1].layout.yaxis.domain[0] > figures[1].layout.annotations[0].y
    crossings = next(trace for trace in figures[0].data if trace.name == "10% and 90% of final")
    metrics = pid_performance(params(), figures[0])[0][2]
    assert list(crossings.x) == [metrics["rise_start"], metrics["rise_end"]]
    np.testing.assert_allclose(crossings.y, [.1, .9])
