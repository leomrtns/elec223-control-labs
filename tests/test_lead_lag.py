from pathlib import Path

import control as ct
import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from control_labs.lead_lag import (DEFAULT_PARAMETERS, filtered_pid_controller, lead_lag_controller,
                                   lead_lag_models, lead_lag_performance, lead_lag_plant, lead_lag_scene)


def test_lead_is_exactly_filtered_pd_with_the_stated_units_and_corners():
    controller, details = lead_lag_controller(DEFAULT_PARAMETERS)
    equivalent = filtered_pid_controller(details["equivalent_kp"], 0., details["equivalent_kd"],
                                         details["equivalent_filter_time"])
    omega = np.geomspace(.001, 10000., 151)
    np.testing.assert_allclose([ct.evalfr(controller, 1j*w) for w in omega],
                               [ct.evalfr(equivalent, 1j*w) for w in omega], rtol=1e-12)
    assert details["zero"] == pytest.approx(10/np.sqrt(3))
    assert details["pole"] == pytest.approx(10*np.sqrt(3))
    assert details["equivalent_kd"] == pytest.approx(20*np.sqrt(3))
    assert ct.dcgain(controller) == pytest.approx(300.)
    assert abs(ct.evalfr(controller, 1e10j)) == pytest.approx(900., rel=1e-8)
    assert np.angle(ct.evalfr(controller, 10j), deg=True) == pytest.approx(30.)


def test_lag_is_exactly_proportional_plus_leaky_integral():
    params = dict(DEFAULT_PARAMETERS, family="Lag", zero=.2, ratio=10.)
    controller, details = lead_lag_controller(params)
    equivalent = ct.tf([300.], [1.]) + ct.tf([54.], [1., .02])
    omega = np.geomspace(.0001, 10000., 151)
    np.testing.assert_allclose([ct.evalfr(controller, 1j*w) for w in omega],
                               [ct.evalfr(equivalent, 1j*w) for w in omega], rtol=1e-12)
    assert details["leakage_rate"] == pytest.approx(.02)
    assert details["leaky_integral_gain"] == pytest.approx(54.)
    assert ct.dcgain(controller) == pytest.approx(3000.)
    assert abs(ct.evalfr(controller, 1e10j)) == pytest.approx(300.)


@pytest.mark.parametrize("family,final", [("Lead", .9375), ("Lag", 150/151)])
def test_same_physical_plant_and_reference_give_expected_final_errors(family, final):
    params = dict(DEFAULT_PARAMETERS, family=family, zero=.2, ratio=10., horizon=20.)
    plant = lead_lag_plant(params)
    np.testing.assert_array_equal(plant.den[0][0], [1., 10., 20.])
    selected, baseline, reference = lead_lag_models(params)
    assert ct.dcgain(selected["system"]) == pytest.approx(final)
    assert ct.dcgain(baseline["system"]) == pytest.approx(.9375)
    assert ct.dcgain(reference["system"]) == pytest.approx(1.)
    metrics = lead_lag_performance(params)
    assert metrics[0]["metrics"]["steady_state_error"] == pytest.approx(1 - final)
    assert metrics[2]["metrics"]["steady_state_error"] == pytest.approx(0.)
    assert [entry["model"]["closed_loop_order"] for entry in metrics] == [3, 2, 4]
    assert all(entry["metrics"]["status"] == "Asymptotically stable" for entry in metrics)


def test_filtered_pid_has_bounded_high_frequency_gain_and_active_states_only():
    full = filtered_pid_controller(350., 300., 50., .02)
    assert len(full.den[0][0]) - 1 == 2
    assert abs(ct.evalfr(full, 1e10j)) == pytest.approx(350 + 50/.02)
    for gains, order in [((30., 70., 0.), 1), ((300., 0., 10.), 1), ((300., 0., 0.), 0)]:
        shape = filtered_pid_controller(*gains, .02)
        assert len(shape.den[0][0]) - 1 == order
        if gains[1] == 0:
            assert all(abs(root) > 1e-10 for root in ct.poles(shape))


def test_zero_comparison_keeps_physical_boundary_modes_and_valid_bode_scale():
    params = dict(DEFAULT_PARAMETERS, kp=0., ki=0., kd=0., damping=0.)
    reference = lead_lag_models(params)[2]
    assert reference["controller_order"] == 0
    assert reference["closed_loop_order"] == 2
    np.testing.assert_allclose(np.sort_complex(reference["poles"]),
                               np.sort_complex([1j*np.sqrt(20), -1j*np.sqrt(20)]))
    rows = lead_lag_performance(params)
    assert rows[2]["metrics"]["status"] == "On stability boundary"
    assert rows[2]["metrics"]["steady_state_error"] is None
    _, frequency = lead_lag_scene(params)
    assert len(frequency.data) == 4  # two nonzero controller magnitudes and phases
    assert any("−∞ dB" in annotation.text for annotation in frequency.layout.annotations)
    assert min(min(trace.y) for trace in frequency.data) > -1000


def test_edited_integral_controller_exposes_instability_instead_of_finite_error():
    params = dict(DEFAULT_PARAMETERS, comparator="PI", kp=0., ki=600., damping=0.)
    performance = lead_lag_performance(params)
    reference = performance[2]
    assert any(root.real > 0 for root in reference["model"]["poles"])
    assert reference["metrics"]["status"] == "Unstable"
    assert reference["metrics"]["final_value"] is None
    assert reference["metrics"]["steady_state_error"] is None
    assert all(np.isfinite(trace.y).all() for figure in lead_lag_scene(params) for trace in figure.data)


def test_lead_sweep_recomputes_shape_and_preserves_the_given_comparison():
    first, last = (lead_lag_scene(dict(DEFAULT_PARAMETERS, phi=phi)) for phi in (5., 50.))
    assert not np.allclose(first[0].data[0].y, last[0].data[0].y)
    np.testing.assert_array_equal(first[0].data[1].y, last[0].data[1].y)
    np.testing.assert_array_equal(first[0].data[2].y, last[0].data[2].y)
    for figures in (first, last):
        assert len(figures) == 2
        assert figures[0].layout.yaxis.title.text == "Displacement q (m)"
        assert figures[1].layout.xaxis2.title.text == "Angular frequency (rad s⁻¹)"
        assert figures[0].layout.meta["reference"] == 1.
        assert [m["closed_loop_order"] for m in figures[0].layout.meta["models"]] == [3, 2, 4]
    controller = lead_lag_models(DEFAULT_PARAMETERS)[0]["controller"]
    bode = lead_lag_scene(DEFAULT_PARAMETERS)[1]
    expected = [20*np.log10(abs(ct.evalfr(controller, 1j*w))) for w in bode.data[0].x]
    np.testing.assert_allclose(bode.data[0].y, expected)


@pytest.mark.parametrize("updates", [dict(mass=0.), dict(damping=-1.), dict(stiffness=0.),
                                      dict(phi=90.), dict(gain=0.),
                                      dict(family="Lag", zero=.2, ratio=1.), dict(filter_time=0.)])
def test_invalid_physical_or_controller_parameters_are_rejected(updates):
    with pytest.raises(ValueError):
        lead_lag_models(dict(DEFAULT_PARAMETERS, **updates))


def test_streamlit_activity_both_shapes_comparison_prefills_and_recording_snapshots():
    root = Path(__file__).parents[1]
    app = AppTest.from_file(str(root / "lecture_app.py"), default_timeout=30).run()
    app.radio(key="activity").set_value("Lead, lag and PID").run()
    assert not app.exception, [error.value for error in app.exception]
    assert app.slider(key="ll_kp_PID").value == 350.
    app.selectbox(key="ll_family").set_value("Lag").run()
    app.number_input(key="ll_zero").set_value(.5).run()
    app.slider(key="ll_ratio").set_value(20.).run()
    app.selectbox(key="ll_comparator").set_value("PI").run()
    assert not app.exception, [error.value for error in app.exception]
    assert app.slider(key="ll_kp_PI").value == 30.
    assert app.slider(key="ll_ki_PI").value == 70.
    app.selectbox(key="ll_family").set_value("Lead").run()
    app.radio(key="recording_mode").set_value("Record GIF").run()
    app.button(key="capture_initial_lead_lag").click().run()
    app.slider(key="ll_phi").set_value(50.).run()
    app.button(key="capture_final_lead_lag").click().run()
    assert not app.exception, [error.value for error in app.exception]
    snapshots = app.session_state["recording_snapshots_lead_lag"]
    assert snapshots["initial"]["phi"] == 30.
    assert snapshots["final"]["phi"] == 50.
    assert snapshots["initial"]["comparator"] == "PI"
    assert "pole" not in snapshots["initial"]
