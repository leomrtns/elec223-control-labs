from pathlib import Path

import control as ct
import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from control_labs.margin_design import (BASELINE_GAIN, CROSSOVER, LAG_CROSSOVER, LEAD_CROSSOVER,
                                        LEAD_DC, margin_design, margin_design_scene, ramp_design, ramp_error)


EXPERIMENTS = (LEAD_DC, LEAD_CROSSOVER, LAG_CROSSOVER)
BASELINE_ERROR = 1/(1 + 3**1.5)


@pytest.mark.parametrize("experiment", EXPERIMENTS)
def test_each_experiment_begins_at_the_same_uncompensated_loop(experiment):
    loop, gain, _, _ = margin_design(experiment)
    assert gain == pytest.approx(BASELINE_GAIN)
    omega = np.geomspace(.01, 100., 21)
    expected = 3**1.5/(1 + 1j*omega)**3
    np.testing.assert_allclose(ct.evalfr(loop, 1j*omega), expected, rtol=1e-12)
    gm, pm, wpc, wgc = ct.margin(loop)
    assert 20*np.log10(gm) == pytest.approx(20*np.log10(8/3**1.5))
    assert pm == pytest.approx(180 - 3*np.rad2deg(np.arctan(np.sqrt(2))))
    assert wpc == pytest.approx(np.sqrt(3))
    assert wgc == pytest.approx(CROSSOVER)


@pytest.mark.parametrize("experiment,settings,expected", [
    (LEAD_DC, {"phi": 40.}, (4.783434, 19.217224, 2.923088, 2.242985, BASELINE_ERROR)),
    (LEAD_CROSSOVER, {"phi": 40.}, (11.409983, 55.793169, 2.923088, np.sqrt(2), .2921409)),
    (LAG_CROSSOVER, {"ratio": 4.}, (2.760794, 11.257598, 1.644600, np.sqrt(2), .0461341)),
])
def test_design_endpoints_give_expected_margins_and_step_errors(experiment, settings, expected):
    loop, gain, zero, pole = margin_design(experiment, **settings)
    gm, pm, phase_cross, gain_cross = ct.margin(loop)
    assert np.all(ct.poles(ct.feedback(loop)).real < 0.)
    error = 1 - ct.dcgain(ct.feedback(loop))
    assert (20*np.log10(gm), pm, phase_cross, gain_cross, error) == pytest.approx(expected, abs=1e-6)

    if experiment == LEAD_DC:
        assert gain == BASELINE_GAIN
        assert gain_cross > CROSSOVER
    else:
        assert abs(ct.evalfr(loop, 1j*CROSSOVER)) == pytest.approx(1., abs=1e-12)
    if experiment == LAG_CROSSOVER:
        assert zero == pytest.approx(.15)
        assert zero/pole == pytest.approx(4.)
    else:
        assert zero < pole
        assert np.sqrt(zero*pole) == pytest.approx(CROSSOVER)


def test_lead_sweep_keeps_baseline_and_bode_axes_fixed():
    first, = margin_design_scene(dict(experiment=LEAD_DC, phi=0.))
    last, = margin_design_scene(dict(experiment=LEAD_DC, phi=40.))
    for axis in ("xaxis", "xaxis2", "yaxis", "yaxis2"):
        assert first.layout[axis].range is not None
        assert first.layout[axis].range == last.layout[axis].range
    assert last.layout.xaxis.type == last.layout.xaxis2.type == "log"
    assert last.layout.yaxis.title.text == "Magnitude (dB)"
    assert last.layout.yaxis2.title.text == "Phase (°)"

    for axis in ("x", "x2"):
        initial_curves = [trace for trace in first.data if trace.xaxis == axis and len(trace.x) > 10]
        final_curves = [trace for trace in last.data if trace.xaxis == axis and len(trace.x) > 10]
        assert len(initial_curves) == len(final_curves) == 2
        np.testing.assert_allclose(initial_curves[0].y, initial_curves[1].y, atol=1e-10)
        unchanged = [np.allclose(start.y, end.y) for start, end in zip(initial_curves, final_curves)]
        assert unchanged.count(True) == 1


def test_margin_markers_match_each_loops_crossovers_and_readouts():
    fig, = margin_design_scene(dict(experiment=LEAD_CROSSOVER, phi=40.))
    margins = [
        ("Uncompensated", 3.748162, 15.793169, 1.732051),
        ("Selected loop", 11.409983, 55.793169, 2.923088),
    ]
    for label, gm_db, pm, wpc in margins:
        gain_marker = next(trace for trace in fig.data
                           if trace.name == "Gain margin" and trace.x[0] == pytest.approx(wpc))
        phase_marker = next(trace for trace in fig.data if trace.name == "Phase margin"
                            and trace.y[0] == pytest.approx(-180 + pm))
        assert gain_marker.yaxis == "y"
        assert gain_marker.x == pytest.approx((wpc, wpc))
        assert gain_marker.y == pytest.approx((-gm_db, 0.))
        assert phase_marker.yaxis == "y2"
        assert phase_marker.x == pytest.approx((CROSSOVER, CROSSOVER))
        assert phase_marker.y[1] == -180.
        readout = next(line for line in fig.layout.title.text.split("<br>") if label in line)
        assert f"PM {pm:.1f}°" in readout
        assert f"GM {gm_db:.2f} dB" in readout


def test_margin_design_available_in_course_and_standalone():
    root = Path(__file__).parents[1]
    app = AppTest.from_file(str(root / "lecture_app.py"), default_timeout=25).run()
    app.radio(key="activity").set_value("Bode margin design").run()
    assert not app.exception, [error.value for error in app.exception]

    app = AppTest.from_file(str(root / "margin_design_app.py"), default_timeout=25).run()
    assert not app.exception, [error.value for error in app.exception]
    for experiment in EXPERIMENTS:
        app.selectbox(key="margin_design_experiment").set_value(experiment).run()
        assert not app.exception, [error.value for error in app.exception]
    app.slider(key="margin_design_ratio").set_value(8.).run()
    app.number_input(key="margin_design_zero").set_value(1.).run()
    assert not app.exception, [error.value for error in app.exception]
    assert any("Unstable" in item.value for item in app.markdown)


@pytest.mark.parametrize("phi,ratio,expected", [
    (0., 1., (30.9638, 10.7058, .3430)),
    (30., 1., (60.9638, 14.7307, .5941)),
    (30., 2., (59.8189, 14.6201, .2972)),
])
def test_lecture_16_design_preserves_crossover_and_reproduces_the_worked_results(phi, ratio, expected):
    loop, _ = ramp_design(phi, ratio)
    gm, pm, _, gain_cross = ct.margin(loop)
    assert gain_cross == pytest.approx(2.)
    assert np.all(ct.poles(ct.feedback(loop)).real < 0.)
    assert (pm, 20*np.log10(gm), ramp_error(loop)) == pytest.approx(expected, abs=5e-5)


def test_lecture_16_can_switch_from_lead_to_lead_and_lag():
    root = Path(__file__).parents[1]
    app = AppTest.from_file(str(root / "margin_design_app.py"), default_timeout=25).run()
    app.radio(key="margin_design_exercise").set_value("Lecture 16 · Unit-ramp tracking").run()
    assert not app.exception
    app.selectbox(key="ramp_experiment").set_value("Lead and lag at 2 rad/s").run()
    assert not app.exception
    assert app.slider(key="ramp_ratio").value == 2.
