"""Recording frames must evaluate the same equations as the live activities."""

import control as ct
import numpy as np
import pytest

from control_labs.recording_scenes import scene_figures
from control_labs.teaching import LOCUS_EXAMPLES, second_order


def trace(fig, name, yaxis=None):
    return next(t for t in fig.data if t.name == name and (yaxis is None or t.yaxis == yaxis))


def test_second_order_frames_recompute_poles_and_step_response():
    params = {"zeta": .6, "omega": 3., "comparison": False, "horizon": 8.}
    poles, response = scene_figures("poles", params)
    expected = second_order(.6, 3.)
    np.testing.assert_allclose(np.sort_complex(np.asarray(poles.data[0].x)+1j*np.asarray(poles.data[0].y)),
                               np.sort_complex(ct.poles(expected)))
    time = np.asarray(response.data[0].x)
    np.testing.assert_allclose(response.data[0].y, ct.step_response(expected, time).outputs)


def test_same_real_part_comparison_is_derived_at_each_frame():
    poles, _ = scene_figures("poles", {"zeta": .5, "omega": 2., "constraint": "Same real part",
                                      "other_omega": 3., "other_zeta": .9})
    comparison = trace(poles, "Comparison poles")
    np.testing.assert_allclose(comparison.x, [-1., -1.])
    np.testing.assert_allclose(np.sort(comparison.y), [-np.sqrt(8.), np.sqrt(8.)])


def test_same_real_part_rejects_an_infeasible_sweep_without_changing_its_parameters():
    from control_labs.recording import transition_parameters
    initial = {"constraint": "Same real part", "zeta": .2, "omega": 5., "other_omega": 1.1}
    final = {"constraint": "Same real part", "zeta": .8, "omega": 2., "other_omega": 1.7}
    frames = transition_parameters(initial, final, 3)
    scene_figures("poles", frames[0])
    scene_figures("poles", frames[-1])
    with pytest.raises(ValueError, match="higher comparison frequency"):
        scene_figures("poles", frames[1])


def test_first_order_instability_is_finite_and_visible():
    poles, response = scene_figures("poles", {"family": "First order", "a": -2., "horizon": 15.})
    np.testing.assert_allclose(poles.data[0].x, [2.])
    assert np.isfinite(response.data[0].y).all()
    assert np.asarray(response.data[0].x)[-1] == 10.
    assert "a=-2" in response.layout.title.text


def test_root_locus_retains_characteristic_roots_at_zero_gain():
    fig, response = scene_figures("root", {"index": 3, "gain": 0.})
    selected = trace(fig, "Characteristic roots: K=0")
    np.testing.assert_allclose(np.sort(selected.x), [-2., -1., 0.])
    np.testing.assert_allclose(response.data[0].y, 0.)


def test_root_locus_shows_lecture_stability_crossing():
    fig, _ = scene_figures("root", {"index": 3, "gain": 6.})
    selected = trace(fig, "Characteristic roots: K=6")
    points = np.asarray(selected.x)+1j*np.asarray(selected.y)
    expected = np.roots(np.polyadd(LOCUS_EXAMPLES[3].denominator, [6.]))
    np.testing.assert_allclose(np.sort_complex(points), np.sort_complex(expected))
    assert "On stability boundary" in fig.layout.title.text


def test_bode_total_uses_normalized_pole_and_selected_zero():
    fig, probe = scene_figures("bode", {"gain": 3., "a": 2., "b": 4., "add_zero": True,
                                       "rhp": True, "integrator": True, "selected": 2.})
    magnitude = trace(fig, "Sum of contributions", "y")
    omega = np.asarray(magnitude.x)
    expected = 3*(2/(1j*omega+2))*(1-1j*omega/4)/(1j*omega)
    np.testing.assert_allclose(magnitude.y, 20*np.log10(abs(expected)))
    value = 3*(2/(2j+2))*(1-2j/4)/(2j)
    time = np.asarray(probe.data[1].x)
    np.testing.assert_allclose(probe.data[1].y, abs(value)*np.sin(2*time+np.angle(value)))


def test_compensator_gain_is_recalculated_from_interpolated_target():
    fig, _, _ = scene_figures("compensation", {"kind": "Lead", "phi": 30., "centre": 4.,
                                               "auto_gain": True, "target": 3.})
    omega = np.asarray(trace(fig, "Loop CP", "y").x)
    alpha = 1/3
    zero, pole = 4*np.sqrt(alpha), 4/np.sqrt(alpha)
    shape = ct.tf([1/zero, 1], [1/pole, 1])
    plant = ct.tf([1], [1, 1])
    gain = 1/abs(ct.evalfr(shape*plant, 3j))
    response = ct.frequency_response(gain*shape*plant, omega)
    np.testing.assert_allclose(trace(fig, "Loop CP", "y").y,
                               20*np.log10(np.asarray(response.magnitude).squeeze()))


def test_manual_compensator_caption_does_not_claim_a_target_crossover():
    fig, _, _ = scene_figures("compensation", {"kind": "Proportional", "auto_gain": False, "gain": 3.})
    assert "manual gain" in fig.layout.title.text
    assert "target" not in fig.layout.title.text


def test_alias_samples_equal_original_at_all_visible_sampling_times():
    fig, = scene_figures("sampling", {"frequency": 70., "sample_rate": 100., "show_hold": True})
    samples = trace(fig, "Shared samples")
    time = np.asarray(samples.x)
    np.testing.assert_allclose(samples.y, np.cos(2*np.pi*30*time), atol=1e-13)
    assert trace(fig, "Held samples").line.shape == "hv"


def test_forward_euler_frame_exposes_numerical_instability():
    poles, response = scene_figures("sampling", {"mode": "Map a continuous pole", "a": 1., "interval": 3.})
    np.testing.assert_allclose(trace(poles, "Forward Euler: z=-2").x, [-2.])
    np.testing.assert_allclose(trace(response, "Forward Euler").y, (-2.)**np.arange(5))
    assert any("first 5 of 21" in item.text for item in response.layout.annotations)


@pytest.mark.parametrize("kind", ["Step", "Impulse"])
def test_zero_transfer_response_preserves_time_grid_and_exact_zero(kind):
    from control_labs.lecture_plots import response_plot
    fig = response_plot([("Zero reference response", ct.tf([0], [1, 3, 2]))], 9., kind)
    values = trace(fig, "Zero reference response")
    np.testing.assert_array_equal(values.y, np.zeros(1800))
    assert values.x[0] == 0 and values.x[-1] == 9.


@pytest.mark.parametrize("activity,params", [
    ("poles", {}), ("root", {}), ("bode", {}), ("compensation", {}), ("sampling", {}),
    ("compensation", {"kind": "Lag", "zero": .2, "ratio": 10.}),
    ("compensation", {"kind": "Proportional", "auto_gain": False, "gain": 10.,
                       "plant_name": "1/[s(s+1)(s+2)] · stability example"}),
    ("poles", {"zeta": 0., "kind": "Impulse"}),
])
def test_every_scene_has_titles_axis_labels_and_finite_visible_data(activity, params):
    for fig in scene_figures(activity, params):
        assert fig.layout.title.text
        assert fig.layout.yaxis.title.text
        assert fig.layout.xaxis.title.text or fig.layout.xaxis2.title.text
        for series in fig.data:
            assert np.isfinite(np.asarray(series.x, dtype=float)).all()
            assert np.isfinite(np.asarray(series.y, dtype=float)).all()


def test_unknown_scene_is_rejected():
    with pytest.raises(ValueError, match="Unknown recording activity"):
        scene_figures("unknown", {})
