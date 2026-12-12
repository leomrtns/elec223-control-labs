import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from control_labs.analogue_digital import (aliasing_pause_fractions, analogue_digital_scene, held_sine,
                                          sample_sequences_match, sampled_sine, signed_alias_frequency)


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


def comparison_parameters(**updates):
    values = dict(reference_frequency=70., candidate_frequency=20., sample_rate=100., amplitude=1.,
                  reference_phase=np.pi/2, candidate_phase=np.pi/2, duration=.1)
    return {**values, **updates}


def trace(figure, name):
    return next(item for item in figure.data if item.name == name)


@pytest.mark.parametrize("candidate", [30., 70., 130., 170., 230.])
def test_cosine_phase_has_exact_lower_and_higher_aliases(candidate):
    p = comparison_parameters()
    p["candidate_frequency"] = candidate
    assert sample_sequences_match(p)
    fig, = analogue_digital_scene(p)
    np.testing.assert_allclose(trace(fig, "Candidate samples").y, trace(fig, "Reference samples").y, atol=3e-14)
    assert trace(fig, "Candidate sine").line.width == 4.5
    assert len(trace(fig, "Sample difference").x) == 0


@pytest.mark.parametrize("candidate, phase, expected", [(30., 0., False), (130., 0., False),
                                                        (30., np.pi, True), (130., np.pi, True),
                                                        (170., 0., True), (170., np.pi, False)])
def test_sine_alias_equality_includes_phase(candidate, phase, expected):
    p = comparison_parameters()
    p.update(reference_phase=0., candidate_frequency=candidate, candidate_phase=phase)
    assert sample_sequences_match(p) is expected


@pytest.mark.parametrize("reference, candidate, reference_phase, candidate_phase, expected", [
    (0., 50., 0., 0., True), (100., 150., np.pi, 0., True),
    (0., 100., np.pi/6, 5*np.pi/6, True),
    (50., 150., np.pi/6, 5*np.pi/6, True),
    (0., 50., np.pi/2, np.pi/2, False),
    (0., 70., 0., 0., False), (50., 70., 0., 0., False),
])
def test_dc_nyquist_and_zero_sequence_degeneracies(reference, candidate, reference_phase, candidate_phase, expected):
    p = comparison_parameters()
    p.update(reference_frequency=reference, candidate_frequency=candidate,
             reference_phase=reference_phase, candidate_phase=candidate_phase)
    assert sample_sequences_match(p) is expected


def test_finite_or_near_match_does_not_imply_infinite_sample_equality():
    p = comparison_parameters()
    p.update(duration=.001, candidate_frequency=20.)
    fig, = analogue_digital_scene(p)
    # This window contains only n=0. Both phases give the same first sample.
    np.testing.assert_array_equal(trace(fig, "Reference samples").y, trace(fig, "Candidate samples").y)
    assert not sample_sequences_match(p)
    assert trace(fig, "Candidate sine").line.width == 1.3
    p["candidate_frequency"] = 30.+1e-8
    assert not sample_sequences_match(p)


def test_candidate_changes_leave_reference_samples_and_hold_numerically_invariant():
    p = comparison_parameters()
    first, = analogue_digital_scene(p)
    p.update(candidate_frequency=130., candidate_phase=0.)
    final, = analogue_digital_scene(p)
    for name in ("Reference sine", "Reference samples", "Held sample voltage"):
        np.testing.assert_array_equal(trace(first, name).x, trace(final, name).x)
        np.testing.assert_array_equal(trace(first, name).y, trace(final, name).y)
    assert not np.array_equal(trace(first, "Candidate samples").y, trace(final, "Candidate samples").y)


def test_scene_shows_each_sample_and_every_nonzero_sample_difference():
    p = comparison_parameters()
    fig, = analogue_digital_scene(p)
    reference, candidate = trace(fig, "Reference samples"), trace(fig, "Candidate samples")
    assert len(reference.x) == len(candidate.x) == 11
    assert candidate.marker.symbol == "circle-open"
    differences = np.asarray(candidate.y)-np.asarray(reference.y)
    indices = np.flatnonzero(abs(differences) > 64*np.finfo(float).eps)
    connectors = trace(fig, "Sample difference")
    assert len(connectors.x) == 3*len(indices)
    for offset, index in enumerate(indices):
        assert connectors.x[3*offset:3*offset+2] == (reference.x[index], reference.x[index])
        assert connectors.y[3*offset:3*offset+2] == (reference.y[index], candidate.y[index])
        assert connectors.x[3*offset+2] is None
    assert trace(fig, "Reference sine").line.color == "#1f77b4"
    assert trace(fig, "Candidate sine").line.color == "#c52635"
    assert trace(fig, "Candidate sine").line.width == 1.3


def test_scene_keeps_one_physical_axis_with_fixed_limits_for_gif():
    fig, = analogue_digital_scene(comparison_parameters())
    assert len(fig.data) == 6
    assert "Reference 70 Hz" in fig.layout.title.text
    assert "candidate 20 Hz" in fig.layout.title.text
    assert tuple(fig.layout.xaxis.range) == (0., .1)
    assert tuple(fig.layout.yaxis.range) == (-1.15, 1.15)
    assert "xaxis2" not in fig.layout
    assert fig.layout.xaxis.title.text == "Time (s)"
    assert fig.layout.yaxis.title.text == "Signal (V)"
    assert all("alias" not in item.name.lower() for item in fig.data)


def test_legacy_frequency_and_phase_remain_accepted_by_scene():
    fig, = analogue_digital_scene(parameters(frequency=170., phase=np.pi/4))
    expected = sampled_sine(parameters(frequency=170., phase=np.pi/4))
    np.testing.assert_array_equal(trace(fig, "Reference sine").y, expected["original"])
    np.testing.assert_array_equal(trace(fig, "Reference samples").y, expected["samples"])


def test_pause_locations_include_all_exact_matches_in_both_sweep_directions():
    initial = comparison_parameters()
    final = dict(initial, candidate_frequency=140.)
    assert aliasing_pause_fractions(initial, final) == pytest.approx((1/12, 5/12, 11/12))
    assert aliasing_pause_fractions(final, initial) == pytest.approx((1/12, 7/12, 11/12))
    initial.update(reference_phase=0., candidate_phase=0.)
    final.update(reference_phase=0., candidate_phase=0.)
    assert aliasing_pause_fractions(initial, final) == pytest.approx((5/12,))
    initial.update(reference_phase=0., candidate_phase=np.pi)
    final.update(reference_phase=0., candidate_phase=np.pi)
    assert aliasing_pause_fractions(initial, final) == pytest.approx((1/12, 11/12))


def test_pause_locations_handle_zero_sequences_and_reject_nonfrequency_sweeps():
    initial = comparison_parameters()
    initial.update(reference_frequency=0., candidate_frequency=20., reference_phase=0., candidate_phase=0.)
    final = dict(initial, candidate_frequency=180.)
    assert aliasing_pause_fractions(initial, final) == pytest.approx((30/160, 80/160, 130/160))
    assert aliasing_pause_fractions(initial, dict(final, sample_rate=110.)) == ()
    assert aliasing_pause_fractions(initial, dict(final, candidate_phase=np.pi/4)) == ()
    assert aliasing_pause_fractions(initial, dict(initial)) == ()
    assert aliasing_pause_fractions(initial, dict(final, candidate_frequency=1e9)) == ()


def test_activity_controls_and_prepared_sweep_through_streamlit():
    app = AppTest.from_string(
        "from control_labs.analogue_digital import analogue_digital_activity\nanalogue_digital_activity()",
        default_timeout=30).run()
    assert not app.exception, [e.value for e in app.exception]
    assert app.slider(key="ad_reference_frequency").value == 70.
    assert app.slider(key="ad_candidate_frequency").value == 20.
    assert app.slider(key="ad_reference_phase_degrees").value == 90.
    assert app.slider(key="ad_candidate_phase_degrees").value == 90.
    app.slider(key="ad_candidate_frequency").set_value(130.).run()
    assert app.slider(key="ad_reference_frequency").value == 70.
    assert app.success
    app.slider(key="ad_candidate_phase_degrees").set_value(45.).run()
    assert app.slider(key="ad_reference_phase_degrees").value == 90.
    assert not app.success
    app.button(key="ad_prepare_sweep").click().run()
    assert not app.exception, [e.value for e in app.exception]
    snapshots = app.session_state["recording_snapshots_analogue_digital"]
    assert snapshots["initial"]["candidate_frequency"] == 20.
    assert snapshots["final"]["candidate_frequency"] == 140.
    for key in ("reference_frequency", "reference_phase", "candidate_phase", "sample_rate", "duration", "amplitude"):
        assert snapshots["initial"][key] == snapshots["final"][key]
    assert snapshots["initial"]["candidate_phase"] == pytest.approx(np.pi/4)
    assert snapshots["initial"]["reference_phase"] == pytest.approx(np.pi/2)
    assert app.radio(key="recording_mode").value == "Record GIF"
    assert app.slider(key="gif_duration_analogue_digital").value == 15.
    assert not app.button(key="create_gif_analogue_digital").disabled
    app.slider(key="ad_sample_rate").set_value(10.).run()
    assert not app.exception, [e.value for e in app.exception]
    assert 0 <= app.slider(key="ad_reference_frequency").value <= 30.
    assert 0 <= app.slider(key="ad_candidate_frequency").value <= 30.
