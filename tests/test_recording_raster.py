"""The GIF raster path keeps the numerical scene and readable physical axes."""

import numpy as np
import plotly.graph_objects as go
import pytest
from plotly.subplots import make_subplots

from control_labs.recording_raster import render_frame, scene_bounds


def test_bounds_cover_entire_sweep_and_ignore_nonfinite_and_domain_coordinates():
    first = go.Figure(go.Scatter(x=[10, 20, np.nan], y=[1, 2, np.inf]))
    first.add_hline(y=0)
    last = go.Figure(go.Scatter(x=[30, 40], y=[-2, 3]))
    bounds = scene_bounds([[first], [last]])
    assert 0 < bounds[(0, "x")][0] < 10
    assert bounds[(0, "x")][1] > 40
    assert bounds[(0, "y")][0] < -2
    assert bounds[(0, "y")][1] > 3
    assert all(np.isfinite(values).all() for values in bounds.values())


def test_logarithmic_shared_axes_include_every_subplot():
    figure = make_subplots(rows=2, cols=1, shared_xaxes=True)
    figure.add_trace(go.Scatter(x=[0, 0.1, 1], y=[1, 2, 3]), row=1, col=1)
    figure.add_trace(go.Scatter(x=[10, 100], y=[4, 5]), row=2, col=1)
    figure.update_xaxes(type="log")
    bounds = scene_bounds([[figure]])
    assert bounds[(0, "x")] == bounds[(0, "x2")]
    assert 0 < bounds[(0, "x")][0] < 0.1
    assert bounds[(0, "x")][1] > 100


def test_raster_preserves_physical_axes_log_scale_and_labels(monkeypatch):
    from control_labs import recording_raster

    figure = make_subplots(rows=2, cols=1, shared_xaxes=True)
    figure.add_trace(go.Scatter(x=[0.1, 1, 10], y=[-1, -3, -20], name="Magnitude"), row=1, col=1)
    figure.add_trace(go.Scatter(x=[0.1, 1, 10], y=[-5, -45, -90], name="Phase"), row=2, col=1)
    figure.update_xaxes(type="log")
    figure.update_xaxes(title_text="Angular frequency (rad s⁻¹)", row=2, col=1)
    figure.update_yaxes(title_text="Magnitude (dB)", row=1, col=1)
    figure.update_yaxes(title_text="Phase (°)", row=2, col=1)
    observed = []
    original_draw = recording_raster.FigureCanvasAgg.draw

    def record_draw(canvas):
        observed.extend((axis.get_xscale(), axis.get_xlabel(), axis.get_ylabel())
                        for axis in canvas.figure.axes)
        return original_draw(canvas)

    monkeypatch.setattr(recording_raster.FigureCanvasAgg, "draw", record_draw)
    image = render_frame([figure], title="Bode construction", caption="Gain K = 10")
    assert image.mode == "RGB" and image.size == (1280, 720)
    assert observed == [("log", "", "Magnitude (dB)"),
                        ("log", "Angular frequency (rad s⁻¹)", "Phase (°)")]
    assert np.asarray(image).std() > 10


def test_frames_really_move_with_fixed_axes_and_no_browser():
    initial = go.Figure(go.Scatter(x=[0, 1], y=[0, 0], name="State", mode="lines+markers"))
    final = go.Figure(go.Scatter(x=[0, 1], y=[1, 1], name="State", mode="lines+markers"))
    for figure in (initial, final):
        figure.update_layout(xaxis_title="Time (s)", yaxis_title="State x")
    bounds = scene_bounds([[initial], [final]])
    first_image = np.asarray(render_frame([initial], title="State response", caption="a = 0", bounds=bounds))
    last_image = np.asarray(render_frame([final], title="State response", caption="a = 1", bounds=bounds))
    assert np.count_nonzero(first_image != last_image) > 2000
    # Title, changing parameters, plot, physical axis labels and legend all draw
    # within the exported image, including the lower label/legend region.
    assert np.any(first_image[15:75] < 150)
    assert np.any(first_image[565:710] < 150)


def test_empty_scene_is_rejected():
    with pytest.raises(ValueError, match="at least one"):
        render_frame([], title="Empty", caption="")


def test_real_poles_keep_a_readable_equal_scale_plane(monkeypatch):
    from control_labs import recording_raster
    from control_labs.lecture_plots import plane

    figure = plane(np.array([-50.0, -5.0, -1.0]))
    sizes = []
    original_draw = recording_raster.FigureCanvasAgg.draw

    def record_draw(canvas):
        result = original_draw(canvas)
        sizes.extend((axis.bbox.width, axis.bbox.height) for axis in canvas.figure.axes)
        return result

    monkeypatch.setattr(recording_raster.FigureCanvasAgg, "draw", record_draw)
    render_frame([figure], title="PID characteristic roots", caption="Kp = 350, Ki = 300, Kd = 50")
    assert sizes[0][0] > 500
    assert sizes[0][1] > 300


def test_two_line_metrics_keep_their_background_and_stay_inside_the_gif(monkeypatch):
    from control_labs import recording_raster
    from control_labs.lecture_plots import plane

    figure = plane(np.array([-50., -5., -1.]))
    figure.add_annotation(x=.5, y=.08, xref="paper", yref="paper", showarrow=False,
                          text="Rise 10–90%: Undefined · Settle 2%: Undefined<br>"
                               "Overshoot: Undefined · Final error: Undefined",
                          font=dict(color="#263545"), bgcolor="white")
    observed = []
    original_draw = recording_raster.FigureCanvasAgg.draw

    def record_draw(canvas):
        result = original_draw(canvas)
        for text in canvas.figure.texts:
            if text.get_text().startswith("Rise 10–90%"):
                observed.append((text.get_text(), text.get_bbox_patch().get_facecolor(),
                                 text.get_window_extent(canvas.get_renderer()).bounds,
                                 text.get_color()))
        return result

    monkeypatch.setattr(recording_raster.FigureCanvasAgg, "draw", record_draw)
    render_frame([figure, figure], title="PID performance", caption="Ki = 600")
    assert len(observed) == 2
    for text, background, (left, bottom, width, height), color in observed:
        assert text.count("\n") == 1
        assert background == (1., 1., 1., 1.)
        assert color == "#263545"
        assert left >= 0 and bottom >= 0
        assert left + width <= 1280 and bottom + height <= 720


def test_three_chart_pole_axis_label_does_not_overlap_response_title(monkeypatch):
    from control_labs import recording_raster
    from control_labs.recording_scenes import scene_figures

    figures = scene_figures("compensation", dict(kind="Lead", phi=30., centre=4.,
                                                 target=2., horizon=8.))
    separations = []
    original_draw = recording_raster.FigureCanvasAgg.draw

    def record_draw(canvas):
        result = original_draw(canvas)
        renderer = canvas.get_renderer()
        roots_label = canvas.figure.axes[2].xaxis.label.get_window_extent(renderer)
        response_title = next(text for text in canvas.figure.texts
                              if text.get_text().startswith("Unit-step response"))
        separations.append(roots_label.y0 - response_title.get_window_extent(renderer).y1)
        return result

    monkeypatch.setattr(recording_raster.FigureCanvasAgg, "draw", record_draw)
    render_frame(figures, title="Margins and compensation", caption="Maximum lead = 30°")
    assert separations[0] >= 5


def test_single_chart_legend_clears_the_parameter_caption(monkeypatch):
    from control_labs import recording_raster

    figure = go.Figure()
    for label in ("Original: 70 Hz", "Alias: 30 Hz", "Shared samples", "Held samples"):
        figure.add_trace(go.Scatter(x=[0., .1], y=[0., 1.], name=label))
    figure.update_layout(xaxis_title="Time (s)", yaxis_title="Amplitude")
    separations = []
    original_draw = recording_raster.FigureCanvasAgg.draw

    def record_draw(canvas):
        result = original_draw(canvas)
        renderer = canvas.get_renderer()
        legend = canvas.figure.legends[0].get_window_extent(renderer)
        caption = next(text for text in canvas.figure.texts if text.get_text() == "f = 70 Hz; fₛ = 100 Hz")
        separations.append(legend.y0 - caption.get_window_extent(renderer).y1)
        return result

    monkeypatch.setattr(recording_raster.FigureCanvasAgg, "draw", record_draw)
    render_frame([figure], title="Sampling", caption="f = 70 Hz; fₛ = 100 Hz")
    assert separations[0] >= 5
