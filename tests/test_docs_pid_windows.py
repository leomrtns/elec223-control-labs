"""Regress the response viewports explicitly requested for the PID tutorials."""

import pytest

from control_labs import recording_raster
from scripts.generate_docs_assets import _figures, examples


@pytest.mark.parametrize("name, seconds", [
    ("pid-p", 1.),
    ("pid-i", 8.),
    ("pid-d", 10.),
    ("pid-pi", 12.),
    ("pid", 1.),
    ("pid-id", 12.),
    ("pid-pid", 1.),
])
def test_requested_pid_windows_survive_scene_generation_and_rasterisation(name, seconds, monkeypatch):
    example = examples()[name]
    for snapshot in (example.initial, example.final, example.still):
        assert snapshot["horizon"] == seconds
    assert example.axis_limits["0.x"] == example.still_axis_limits["0.x"] == [0., seconds]

    initial, final = _figures(example, example.initial), _figures(example, example.final)
    for figures in (initial, final):
        assert tuple(figures[0].layout.xaxis.range) == (0., seconds)
        assert figures[0].data[0].x[0] == 0.
        assert figures[0].data[0].x[-1] == pytest.approx(seconds)

    bounds = recording_raster.scene_bounds([initial, final])
    assert bounds[(0, "x")] == (0., seconds)
    displayed = []
    original_draw = recording_raster.FigureCanvasAgg.draw

    def capture_draw(canvas):
        result = original_draw(canvas)
        displayed.append(canvas.figure.axes[0].get_xlim())
        return result

    monkeypatch.setattr(recording_raster.FigureCanvasAgg, "draw", capture_draw)
    recording_raster.render_frame(final, title="PID control", caption=name, bounds=bounds)
    assert displayed == [(0., seconds)]
