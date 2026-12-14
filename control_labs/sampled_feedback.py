"""Compare continuous feedback with exact feedback using held commands."""

from dataclasses import dataclass

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from .compat import plotly_chart
from .lecture_plots import finish, line, plane
from .recording import recording_panel


LECTURE_INTERVAL = float(np.log(2.) / 2)
HOLD_INTERVALS = 5


@dataclass(frozen=True)
class SampledFeedbackResponse:
    poles: np.ndarray
    sample_times: np.ndarray
    samples: np.ndarray
    commands: np.ndarray
    time: np.ndarray
    held: np.ndarray
    continuous: np.ndarray


def sampled_feedback_response(gain, interval, delay=False):
    """Solve five exact hold intervals with y(0)=1 and zero command prehistory."""
    if not np.isfinite(gain) or gain < 0.:
        raise ValueError("Feedback gain must be finite and nonnegative.")
    if not np.isfinite(interval) or interval <= 0.:
        raise ValueError("Sampling interval must be finite and positive.")
    a = np.exp(-2 * interval)
    b = -np.expm1(-2 * interval) / 2
    poles = np.roots([1., -a, b * gain]) if delay else np.array([a - b * gain])
    sample_times = interval * np.arange(HOLD_INTERVALS + 1)
    samples = np.empty(HOLD_INTERVALS + 1)
    samples[0] = 1.
    commands = np.empty(HOLD_INTERVALS)
    previous = 0.
    for k in range(HOLD_INTERVALS):
        current = samples[k]
        commands[k] = -gain * (previous if delay else current)
        samples[k + 1] = a * current + b * commands[k]
        previous = current

    # Include each switch instant once. The output is continuous, even when the command jumps.
    elapsed = np.linspace(0., interval, 80, endpoint=False)
    time = (sample_times[:-1, None] + elapsed).ravel()
    held = samples[:-1, None] * np.exp(-2 * elapsed) - commands[:, None] * np.expm1(-2 * elapsed) / 2
    time = np.r_[time, sample_times[-1]]
    held = np.r_[held.ravel(), samples[-1]]
    continuous = np.exp(-(2 + gain) * time)
    return SampledFeedbackResponse(poles, sample_times, samples, commands, time, held, continuous)


def sampled_feedback_scene(parameters):
    """Render exact trajectories and the sampled poles for exploration or recording."""
    model = sampled_feedback_response(**parameters)
    radius = float(np.max(np.abs(model.poles)))
    if abs(radius - 1.) <= 1e-9:
        status = "On the unit circle"
    else:
        status = "Asymptotically stable" if radius < 1. else "Unstable"
    z_plane = plane(model.poles, f"{status}<br>Largest pole modulus = {radius:.3f}", unit_circle=True)
    z_plane.update_traces(showlegend=False, selector=dict(name="Zeros"))

    response = go.Figure()
    line(response, model.time, model.continuous, "Continuous feedback", 0, "dash")
    line(response, model.time, model.held, "Feedback with held commands", 1)
    line(response, model.sample_times, model.samples, "Sampled output", 1, mode="markers")
    response.data[-1].update(
        customdata=np.arange(model.sample_times.size),
        hovertemplate="Sample %{customdata}<br>t = %{x:.4g} s<br>y = %{y:.4g}<extra></extra>",
    )
    response.add_hline(y=0., line_color="#9ca3af")
    response = finish(response, "Free response from y(0) = 1", "Time (s)", "Output y")
    return [z_plane, response]


def sampled_feedback_activity():
    st.title("Sampled feedback")
    st.caption("Lectures 12–13 · Exact held-input dynamics · Proportional feedback")
    st.write("Predict whether a stable continuous feedback loop stays stable when the controller holds "
             "each command until the next sample.")
    gain = st.sidebar.slider("Feedback gain K", 0., 12., 2., .1, key="sampled_feedback_gain")
    interval = st.sidebar.number_input("Sampling interval T (s)", .02, .5, LECTURE_INTERVAL,
                                       .01, format="%.6f", key="sampled_feedback_interval")
    delay = st.sidebar.toggle("One-tick computation delay", False, key="sampled_feedback_delay")
    st.latex(r"\dot y=-2y+u,\quad a=e^{-2T},\quad b=(1-a)/2,\quad y_{k+1}=ay_k+bu_k")
    st.latex(r"u(t)=-Ky(t)\quad\Longrightarrow\quad s=-(2+K)")
    if delay:
        st.latex(r"u_k=-Ky_{k-1},\quad z^2-az+bK=0")
        st.caption("The first held command is zero. Subsequent commands use the previous measurement.")
    else:
        st.latex(r"u_k=-Ky_k,\quad z=a-bK")
    parameters = dict(gain=gain, interval=interval, delay=delay)
    z_plane, response = sampled_feedback_scene(parameters)
    left, right = st.columns(2)
    with left:
        plotly_chart(z_plane, config={"displaylogo": False})
    with right:
        plotly_chart(response, config={"displaylogo": False})
    st.caption("Each solid segment follows the continuous plant under a constant command. Markers show "
               "the output at the sampling instants. The first five hold intervals are displayed.")
    st.write(r"At the default interval $T=(\ln 2)/2$ s, try gains 2, 6 and 8 with no computation delay. "
             "Find an interval that restores decay at gain 8. Then set $T=0.1$ s and $K=12$ and compare "
             "the immediate and delayed commands.")
    recording_panel("sampled_feedback", parameters, sampled_feedback_scene)
