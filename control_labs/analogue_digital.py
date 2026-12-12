"""Sine-wave sampling, signed aliases and a zero-order hold."""

from copy import deepcopy

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from .compat import plotly_chart
from .lecture_plots import COLORS


def signed_alias_frequency(frequency, sample_rate):
    """Represent a frequency in the baseband [-fs/2, fs/2), in Hz."""
    if not np.isfinite(frequency) or not np.isfinite(sample_rate) or sample_rate <= 0:
        raise ValueError("Frequency must be finite and the sampling rate must be positive.")
    return float(frequency - sample_rate*np.floor(frequency/sample_rate + .5))


def _parameters(params):
    values = {"frequency": 70., "sample_rate": 100., "amplitude": 1., "phase": 0., "duration": .1}
    values.update(params)
    if not all(np.isfinite(value) for value in values.values()):
        raise ValueError("Signal parameters must be finite.")
    if values["frequency"] < 0 or values["amplitude"] < 0:
        raise ValueError("Signal frequency and amplitude must be nonnegative.")
    if values["sample_rate"] <= 0 or values["duration"] <= 0:
        raise ValueError("Sampling rate and time window must be positive.")
    if values["duration"]*values["sample_rate"] > 10000:
        raise ValueError("Choose a window with at most 10000 sampling intervals.")
    return values


def _samples(params):
    p = _parameters(params)
    intervals = p["duration"]*p["sample_rate"]
    tolerance = 16*np.finfo(float).eps*max(1., intervals)
    index = np.arange(int(np.floor(intervals+tolerance)) + 1)
    sample_times = index/p["sample_rate"]
    # Round-off at an exact final sampling instant should keep that endpoint.
    if sample_times[-1] > p["duration"] and sample_times[-1]-p["duration"] <= tolerance/p["sample_rate"]:
        sample_times[-1] = p["duration"]
    values = p["amplitude"]*np.sin(2*np.pi*p["frequency"]*index/p["sample_rate"] + p["phase"])
    return sample_times, values


def held_sine(params, time):
    """Return the most recent sample on every interval [nT, (n+1)T)."""
    p = _parameters(params)
    time = np.asarray(time, dtype=float)
    if not np.isfinite(time).all() or np.any(time < 0) or np.any(time > p["duration"]):
        raise ValueError("Hold evaluation times must lie within the signal window.")
    sample_times, samples = _samples(p)
    index = np.searchsorted(sample_times, time, side="right") - 1
    return samples[index]


def sampled_sine(params):
    """Calculate continuous curves and their common sample sequence."""
    p = _parameters(params)
    sample_times, samples = _samples(p)
    count = min(100000, max(4000, int(np.ceil(80*p["frequency"]*p["duration"])) + 1))
    time = np.unique(np.r_[np.linspace(0, p["duration"], count), sample_times])
    alias = signed_alias_frequency(p["frequency"], p["sample_rate"])
    original = p["amplitude"]*np.sin(2*np.pi*p["frequency"]*time + p["phase"])
    alias_values = p["amplitude"]*np.sin(2*np.pi*alias*time + p["phase"])
    return {"time": time, "original": original, "alias": alias_values,
            "sample_times": sample_times, "samples": samples,
            "held": held_sine(p, time), "alias_frequency": alias}


def analogue_digital_scene(params):
    """Return the numerical signal scene shared by the activity and its GIF."""
    p = _parameters(params)
    data = sampled_sine(p)
    alias = data["alias_frequency"]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.18,
                        subplot_titles=("Analogue sine, signed alias and common samples", "Zero-order hold"))
    for values, label, colour, dash in [
        (data["original"], f"Analogue: {p['frequency']:.3g} Hz", COLORS[0], None),
        (data["alias"], f"Signed alias: {alias:.3g} Hz", COLORS[1], "dash"),
    ]:
        fig.add_trace(go.Scatter(x=data["time"], y=values, name=label,
                                mode="lines", line=dict(color=colour, width=2, dash=dash)), row=1, col=1)
    for row in (1, 2):
        fig.add_trace(go.Scatter(x=data["sample_times"], y=data["samples"], mode="markers",
                                name=f"Samples: {p['sample_rate']:.3g} samples/s", showlegend=row == 1,
                                marker=dict(color=COLORS[2], size=8)), row=row, col=1)
    hold_time, hold_values = data["sample_times"], data["samples"]
    if hold_time[-1] < p["duration"]:
        hold_time = np.r_[hold_time, p["duration"]]
        hold_values = np.r_[hold_values, hold_values[-1]]
    fig.add_trace(go.Scatter(x=hold_time, y=hold_values, mode="lines", name="Held sample voltage",
                            line=dict(shape="hv", color=COLORS[3], width=3)), row=2, col=1)
    limit = 1.15*max(p["amplitude"], .1)
    fig.update_xaxes(range=[0, p["duration"]], title_text="Time (s)", row=2, col=1)
    fig.update_xaxes(range=[0, p["duration"]], row=1, col=1)
    fig.update_yaxes(range=[-limit, limit], title_text="Signal (V)", row=1, col=1)
    fig.update_yaxes(range=[-limit, limit], title_text="Held signal (V)", row=2, col=1)
    fig.update_layout(title=(f"f={p['frequency']:.3g} Hz, fₛ={p['sample_rate']:.3g} Hz, "
                             f"signed alias={alias:.3g} Hz<br>"
                             f"A={p['amplitude']:.3g} V, phase={np.rad2deg(p['phase']):.3g}°"),
                      height=650, template="plotly_white", margin=dict(l=60, r=25, t=115, b=95),
                      legend=dict(orientation="h", y=-.2), font=dict(size=15))
    return [fig]


def analogue_digital_activity():
    st.title("From an analogue sine wave to digital samples")
    st.caption("Lectures 10–13 · Aliasing, phase and the zero-order hold")
    st.info("Predict the sampled waveform as the analogue frequency crosses half the sampling rate, "
            "then crosses a complete sampling rate.")
    sample_rate = st.sidebar.slider("Sampling rate fₛ (samples/s)", 10., 500., 100., 10., key="ad_sample_rate")
    frequency = st.sidebar.slider("Analogue frequency f (Hz)", 0., 3*sample_rate,
                                  min(70., 3*sample_rate), 1., key="ad_frequency")
    amplitude = st.sidebar.slider("Amplitude A (V)", .1, 2., 1., .1, key="ad_amplitude")
    degrees = st.sidebar.slider("Phase φ (degrees)", -180., 180., 0., 5., key="ad_phase_degrees")
    duration = st.sidebar.slider("Signal time window (s)", .02, .5, .1, .01, key="ad_duration")
    params = dict(frequency=frequency, sample_rate=sample_rate, amplitude=amplitude,
                  phase=float(np.deg2rad(degrees)), duration=duration)
    alias = signed_alias_frequency(frequency, sample_rate)
    st.latex(r"x(t)=A\sin(2\pi ft+\varphi),\qquad T=1/f_s,\qquad "
             r"x[n]=A\sin(2\pi f n/f_s+\varphi)")
    st.latex(r"f_b=f-f_s\left\lfloor f/f_s+\tfrac12\right\rfloor,\quad "
             r"-f_s/2\leq f_b<f_s/2,\qquad x[n]=A\sin(2\pi f_b n/f_s+\varphi)")
    st.write(f"Signed baseband frequency: **{alias:.4g} Hz**; apparent frequency magnitude: "
             f"**{abs(alias):.4g} Hz**; Nyquist frequency: **{sample_rate/2:.4g} Hz**.")
    st.write(f"The digital angular frequency is Ω=2πf/fₛ={2*np.pi*frequency/sample_rate:.4g} rad/sample. "
             "Adding any integer multiple of 2π gives the same discrete-time sinusoid.")
    if alias < 0:
        st.caption("The signed alias is negative. Expressing it at positive frequency reverses the sine's "
                   "phase: sin(−ωt+φ)=sin(ωt+π−φ). Both forms give the same samples.")
    if frequency >= sample_rate/2:
        st.warning("General reconstruction requires fₛ>2f and an analogue anti-alias filter before sampling.")
    for figure in analogue_digital_scene(params):
        plotly_chart(figure)
    st.latex(r"x_h(t)=x[n],\qquad nT\leq t<(n+1)T")
    st.caption("A zero-order hold keeps each sample voltage constant until the next sample. "
               "The dots identify measurements; the staircase describes the held output between them. "
               "At a whole multiple of fₛ, all samples equal A sin(φ). Phase therefore matters when "
               "interpreting a constant sample sequence.")
    if st.sidebar.button("Prepare frequency sweep", key="ad_prepare_sweep"):
        initial = dict(params, frequency=.1*sample_rate)
        final = dict(params, frequency=2.2*sample_rate)
        st.session_state["recording_snapshots_analogue_digital"] = {
            "initial": deepcopy(initial), "final": deepcopy(final)}
        st.session_state["recording_mode"] = "Record GIF"
    st.sidebar.caption("The prepared sweep increases f from 0.1fₛ to 2.2fₛ. Its eight-second "
                       "playback default gives time to follow several alias-frequency folds.")
    from .recording import recording_panel
    recording_panel("analogue_digital", params, renderer=analogue_digital_scene)
