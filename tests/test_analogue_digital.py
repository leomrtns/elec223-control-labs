import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from control_labs.analogue_digital import (analogue_digital_scene, held_sine,
                                          sampled_sine, signed_alias_frequency)


def parameters(**updates):
    values = dict(frequency=70., sample_rate=100., amplitude=1., phase=0., duration=.1)
    return {**values, **updates}


@pytest.mark.parametrize("frequency, expected", [(10., 10.), (50., -50.), (70., -30.),
                                                (100., 0.), (170., -30.), (220., 20.)])
@pytest.mark.parametrize("phase", [0., np.pi/4, -np.pi/2])
def test_signed_alias_preserves_sine_samples_across_multiple_folds(frequency, expected, phase):
    p = parameters()
    p.update(frequency=frequency, phase=phase)
    data = sampled_sine(p)
    assert signed_alias_frequency(frequency, 100.) == expected
    alias_samples = np.sin(2*np.pi*expected*data["sample_times"] + phase)
    np.testing.assert_allclose(data["samples"], alias_samples, atol=2e-13)


def test_unsigned_alias_requires_the_sine_phase_reversal():
    p = parameters()
    data = sampled_sine(p)
    samples_at_positive_alias = np.sin(2*np.pi*30.*data["sample_times"])
    np.testing.assert_allclose(data["samples"], -samples_at_positive_alias, atol=1e-13)
    assert np.max(abs(data["samples"]-samples_at_positive_alias)) > 1.


def test_hold_uses_the_recent_sample_and_is_right_continuous():
    p = parameters()
    t = np.array([0., .01-1e-7, .01, .01+1e-7, .02])
    y = held_sine(p, t)
    np.testing.assert_allclose(y[:2], [0., 0.], atol=1e-13)
    sample_one = np.sin(2*np.pi*.7)
    np.testing.assert_allclose(y[2:4], [sample_one, sample_one], atol=1e-13)
    assert y[4] == pytest.approx(np.sin(2*np.pi*1.4))


def test_last_fractional_interval_keeps_last_sample_until_window_end():
    p = parameters()
    p["duration"] = .105
    expected = np.sin(2*np.pi*70*.1)
    assert held_sine(p, [.101, .105]) == pytest.approx([expected, expected])
    fig, = analogue_digital_scene(p)
    held_trace = next(trace for trace in fig.data if trace.name == "Held sample voltage")
    assert held_trace.line.shape == "hv"
    assert held_trace.x[-1] == .105
    assert held_trace.y[-1] == pytest.approx(held_trace.y[-2])


def test_integer_final_sample_is_retained_despite_float_roundoff():
    p = parameters()
    p.update(sample_rate=50., duration=.58)
    samples = sampled_sine(p)
    assert len(samples["samples"]) == 30
    assert samples["sample_times"][-1] == pytest.approx(.58)
    assert np.all(samples["sample_times"] <= .58)


def test_whole_sampling_frequency_gives_a_phase_dependent_constant_sequence():
    p = parameters()
    p.update(frequency=200., phase=np.pi/4, amplitude=1.5)
    data = sampled_sine(p)
    np.testing.assert_allclose(data["samples"], 1.5/np.sqrt(2), atol=1e-13)


@pytest.mark.parametrize("update", [{"frequency": -1.}, {"sample_rate": 0.},
                                    {"phase": np.inf}, {"duration": 0.}, {"amplitude": -1.}])
def test_invalid_signal_parameters_are_rejected(update):
    p = parameters()
    p.update(update)
    with pytest.raises(ValueError):
        sampled_sine(p)


def test_scene_keeps_physical_units_and_fixed_limits_for_gif():
    fig, = analogue_digital_scene(parameters())
    assert len(fig.data) == 5
    assert "signed alias=-30" in fig.layout.title.text
    assert tuple(fig.layout.xaxis.range) == tuple(fig.layout.xaxis2.range) == (0., .1)
    assert tuple(fig.layout.yaxis.range) == tuple(fig.layout.yaxis2.range) == (-1.15, 1.15)
    assert fig.layout.xaxis2.title.text == "Time (s)"
    assert fig.layout.yaxis.title.text == "Signal (V)"


def test_activity_controls_and_prepared_sweep_through_streamlit():
    app = AppTest.from_string(
        "from control_labs.analogue_digital import analogue_digital_activity\nanalogue_digital_activity()",
        default_timeout=30).run()
    assert not app.exception, [e.value for e in app.exception]
    app.slider(key="ad_frequency").set_value(220.).run()
    app.slider(key="ad_phase_degrees").set_value(45.).run()
    assert not app.exception, [e.value for e in app.exception]
    app.button(key="ad_prepare_sweep").click().run()
    assert not app.exception, [e.value for e in app.exception]
    snapshots = app.session_state["recording_snapshots_analogue_digital"]
    assert snapshots["initial"]["frequency"] == 10.
    assert snapshots["final"]["frequency"] == pytest.approx(220.)
    assert snapshots["initial"]["phase"] == pytest.approx(np.pi/4)
    assert app.radio(key="recording_mode").value == "Record GIF"
    assert app.slider(key="gif_duration_analogue_digital").value == 8.
    assert not app.button(key="create_gif_analogue_digital").disabled
    app.slider(key="ad_sample_rate").set_value(10.).run()
    assert not app.exception, [e.value for e in app.exception]
    assert 0 <= app.slider(key="ad_frequency").value <= 30.
