from io import BytesIO

import numpy as np
from PIL import Image
import plotly.graph_objects as go
import pytest

from control_labs.recording import (equation_caption, make_gif, snapshot_parameters,
                                     transition_parameters)


def test_interpolation_preserves_snapshots_and_model_choices():
    initial = {"gain": 0.0, "index": 3, "show_rules": True}
    final = {"gain": 6.0, "index": 3, "show_rules": True}
    frames = transition_parameters(initial, final, 3)
    assert frames == [initial, {"gain": 3.0, "index": 3, "show_rules": True}, final]
    frames[0]["gain"] = 4
    assert initial["gain"] == 0


@pytest.mark.parametrize("final", [
    {"gain": 2.0, "index": 1}, {"gain": float("nan"), "index": 0},
    {"gain": 0.0, "index": 0}, {"gain": 2.0},
])
def test_rejects_incompatible_or_static_snapshots(final):
    with pytest.raises(ValueError):
        transition_parameters({"gain": 0.0, "index": 0}, final, 3)


@pytest.mark.parametrize("duration", [3, 8, 15])
def test_export_is_decodable_has_exact_duration_and_recomputes_models(duration):
    gains = []

    def render(params):
        gain = params["gain"]
        gains.append(gain)
        # Nonlinear output catches an exporter that merely blends endpoint curves.
        return [go.Figure(go.Scatter(x=[0, 1], y=[0, gain**2], name="Output"))
                .update_layout(title=f"K={gain:g}", xaxis_title="Time (s)", yaxis_title="Output")]

    data = make_gif({"gain": 0.0}, {"gain": 2.0}, duration, render, fps=2)
    with Image.open(BytesIO(data)) as gif:
        assert gif.size == (1280, 720)
        assert gif.info["loop"] == 0
        assert gif.n_frames == duration * 2
        elapsed = 0
        endpoints = []
        for i in range(gif.n_frames):
            gif.seek(i)
            elapsed += gif.info["duration"]
            if i in (0, gif.n_frames - 1):
                endpoints.append(np.array(gif.convert("RGB")))
        assert elapsed == duration * 1000
        assert not np.array_equal(*endpoints)
    assert gains == pytest.approx(np.linspace(0, 2, duration * 2))


def test_duration_limits():
    for duration in (2.9, 15.1, float("nan")):
        with pytest.raises(ValueError, match="duration"):
            make_gif({"gain": 0.0}, {"gain": 2.0}, duration, lambda _: [])


def test_endpoint_pauses_preserve_eight_second_loop_and_exact_models():
    values = []

    def render(params):
        values.append(params["gain"])
        return [go.Figure(go.Scatter(x=[0, 1], y=[0, params["gain"]**2], name="Output"))]

    data = make_gif({"gain": 0.0}, {"gain": 2.0}, 8., render, fps=5, endpoint_hold=.8)
    with Image.open(BytesIO(data)) as gif:
        assert gif.n_frames == 32
        assert gif.info["loop"] == 0
        durations = []
        for i in range(gif.n_frames):
            gif.seek(i)
            durations.append(gif.info["duration"])
        assert durations[0] == durations[-1] == 1000
        assert sum(durations) == 8000
    assert values == pytest.approx(np.linspace(0, 2, 32))


def test_slow_sweep_visits_exact_alias_values_and_pauses_without_extending_duration():
    values = []

    def render(params):
        values.append(params["candidate_frequency"])
        return [go.Figure(go.Scatter(x=[0, 1], y=[0, values[-1]], name="Candidate"))]

    data = make_gif({"candidate_frequency": 20.}, {"candidate_frequency": 140.}, 15., render,
                    fps=5, endpoint_hold=.8, pause_at=(1/12, 5/12, 11/12))
    assert values[0] == 20. and values[-1] == 140.
    assert np.all(np.diff(values) > 0)
    matching_indices = [next(i for i, value in enumerate(values) if np.isclose(value, target))
                        for target in (30., 70., 130.)]
    with Image.open(BytesIO(data)) as gif:
        durations = []
        for index in range(gif.n_frames):
            gif.seek(index)
            durations.append(gif.info["duration"])
        assert sum(durations) == 15000
        assert durations[0] == durations[-1] == 1000
        assert all(durations[index] == 1000 for index in matching_indices)


@pytest.mark.parametrize("positions", [(-.1,), (1.,), (float("nan"),), (.5, .5001)])
def test_invalid_or_unresolvable_pause_positions_are_rejected(positions):
    with pytest.raises(ValueError, match="[Pp]ause"):
        make_gif({"gain": 0.}, {"gain": 1.}, 3., lambda _: [], fps=5, pause_at=positions)


@pytest.mark.parametrize("hold", [-1., float("nan"), 4.])
def test_invalid_endpoint_holds_are_rejected(hold):
    with pytest.raises(ValueError, match="[Ee]ndpoint"):
        make_gif({"gain": 0.0}, {"gain": 2.0}, 8., lambda _: [], fps=5, endpoint_hold=hold)


def test_snapshots_exclude_inactive_controls_and_derived_readouts():
    assert snapshot_parameters("bode", dict(add_zero=False, b=4.0, rhp=True, gain=2.0)) == {
        "add_zero": False, "gain": 2.0}
    values = snapshot_parameters("compensation", dict(kind="Lead", auto_gain=True, gain=2.0,
                                                       zero=1.0, pole=3.0, phi=30.0, centre=4.0))
    assert "gain" not in values and "zero" not in values and "pole" not in values
    assert values["phi"] == 30.0
    assert "unit force" in equation_caption("pid", {"kind": "Open loop"})
