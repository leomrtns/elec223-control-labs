"""Figures with consistent colours and physical axis labels for lecture projection."""

import control as ct
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .model import frequency_response

COLORS = ["#16798c", "#ba543b", "#7352a2", "#617b31"]


def finish(fig, title, x, y, height=420):
    fig.update_layout(title=title, xaxis_title=x, yaxis_title=y, height=height,
                      template="plotly_white", margin=dict(l=45, r=20, t=65, b=45),
                      legend=dict(orientation="h", y=-0.22), font=dict(size=15))
    return fig


def line(fig, x, y, name, index=0, dash=None, mode="lines"):
    fig.add_trace(go.Scatter(x=x, y=y, name=name, mode=mode,
                            line=dict(color=COLORS[index % 4], width=3, dash=dash),
                            marker=dict(color=COLORS[index % 4], size=9)))


def plane(poles, title="Pole locations", zeros=(), unit_circle=False):
    fig = go.Figure()
    if unit_circle:
        theta = np.linspace(0, 2*np.pi, 250)
        line(fig, np.cos(theta), np.sin(theta), "Unit circle", 3, "dot")
    for points, name, symbol, colour in [(poles, "Poles", "x", COLORS[0]),
                                          (zeros, "Zeros", "circle-open", COLORS[1])]:
        points = np.asarray(points)
        fig.add_trace(go.Scatter(x=points.real, y=points.imag, mode="markers", name=name,
                                marker=dict(symbol=symbol, size=13, color=colour, line_width=2)))
    fig.add_vline(x=0, line_color="#9ca3af")
    fig.add_hline(y=0, line_color="#9ca3af")
    fig.update_yaxes(scaleanchor="x", scaleratio=1)
    return finish(fig, title, "Real part" if unit_circle else "Real part (s⁻¹)",
                  "Imaginary part" if unit_circle else "Imaginary part (rad s⁻¹)")


def response_plot(systems, horizon=15., kind="Step", *, sample_count=1800):
    fig = go.Figure()
    growth = max([0.] + [float(np.max(ct.poles(system).real))
                          for _, system in systems if len(ct.poles(system))])
    shortened = growth > 0 and horizon*growth > 20
    if shortened:
        horizon = 20/growth
    time = np.linspace(0, horizon, sample_count)
    for i, (name, system) in enumerate(systems):
        if not np.any(system.num[0][0]):
            # Zero gain has an identically zero reference response. Keep the
            # requested time grid without asking a solver for a zero-state model.
            line(fig, time, np.zeros_like(time), name, i)
        else:
            result = ct.step_response(system, time) if kind == "Step" else ct.impulse_response(system, time)
            line(fig, result.time, result.outputs.squeeze(), name, i)
    if kind == "Step":
        fig.add_hline(y=1, line_dash="dot", line_color="#9ca3af")
    if shortened:
        fig.add_annotation(text="Time window shortened for growing modes", x=0.5, y=1.12,
                           xref="paper", yref="paper", showarrow=False, font=dict(size=11))
    return finish(fig, f"{kind} response", "Time (s)", "Output")


def sampled_mode_plot(poles, interval, methods, count=21, growth_limit=20.):
    """Display exact sampled free modes, shortening an explosive time window.

    All methods retain the same sample instants and their actual amplitudes.
    Truncation changes only the displayed interval, never clips or rescales data.
    """
    largest = max(abs(pole) for pole in poles)
    displayed = count
    if largest > 1:
        last_bounded_sample = int(np.floor(np.log(growth_limit)/np.log(largest) + 1e-12))
        displayed = min(count, max(2, last_bounded_sample + 1))
    steps = np.arange(displayed)
    fig = go.Figure()
    for i, (method, pole) in enumerate(zip(methods, poles)):
        line(fig, interval*steps, pole**steps, method, i, mode="lines+markers")
    if displayed < count:
        fig.add_annotation(text=f"Showing first {displayed} of {count} samples: later growing modes omitted",
                           x=0.5, y=1.1, xref="paper", yref="paper", showarrow=False,
                           font=dict(size=11))
    return finish(fig, "Free response · x₀=1", "Time (s)", "State xₖ")


def bode(systems, omega):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08)
    for i, (name, system) in enumerate(systems):
        mag, phase = frequency_response(system, omega)
        for row, values in [(1, mag), (2, phase)]:
            fig.add_trace(go.Scatter(x=omega, y=values, name=name, legendgroup=name,
                                    showlegend=row == 1, line=dict(color=COLORS[i % 4], width=3)), row=row, col=1)
    fig.add_hline(y=0, line_dash="dot", row=1, col=1)
    fig.add_hline(y=-180, line_dash="dot", row=2, col=1)
    fig.update_xaxes(type="log")
    fig.update_xaxes(title_text="Angular frequency (rad s⁻¹)", row=2, col=1)
    fig.update_yaxes(title_text="Magnitude (dB)", row=1, col=1)
    fig.update_yaxes(title_text="Phase (°)", row=2, col=1)
    fig.update_layout(height=580, template="plotly_white", margin=dict(l=50, r=20, t=20, b=60),
                      legend=dict(orientation="h", y=-0.2), font=dict(size=15))
    return fig
