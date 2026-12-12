"""Compare analogue sine waves through samples and a zero-order hold."""

from copy import deepcopy

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from .compat import plotly_chart


def signed_alias_frequency(frequency, sample_rate):
    """Represent a frequency in the baseband [-fs/2, fs/2), in Hz."""
    if not np.isfinite(frequency) or not np.isfinite(sample_rate) or sample_rate <= 0:
        raise ValueError("Frequency must be finite and the sampling rate must be positive.")
    return float(frequency - sample_rate*np.floor(frequency/sample_rate + .5))


def _parameters(params):
    values = {"frequency": 70., "sample_rate": 100., "amplitude": 1., "phase": 0., "duration": .1}
    values.update({key: params[key] for key in values if key in params})
    if not all(np.isfinite(value) for value in values.values()):
        raise ValueError("Signal parameters must be finite.")
    if values["frequency"] < 0 or values["amplitude"] < 0:
        raise ValueError("Signal frequency and amplitude must be nonnegative.")
    if values["sample_rate"] <= 0 or values["duration"] <= 0:
        raise ValueError("Sampling rate and time window must be positive.")
    if values["duration"]*values["sample_rate"] > 10000:
        raise ValueError("Choose a window with at most 10000 sampling intervals.")
    return values


def _comparison_parameters(params):
    """Keep reference and candidate controls independent, including their phases."""
    values = {"reference_frequency": params.get("frequency", 70.), "candidate_frequency": 20.,
              "sample_rate": 100., "amplitude": 1., "reference_phase": params.get("phase", np.pi/2),
              "candidate_phase": params.get("phase", np.pi/2), "duration": .1}
    values.update({key: params[key] for key in values if key in params})
    if "candidate_phase" not in params:
        values["candidate_phase"] = values["reference_phase"]
    for role in ("reference", "candidate"):
        _parameters(dict(frequency=values[f"{role}_frequency"], phase=values[f"{role}_phase"],
                         sample_rate=values["sample_rate"], amplitude=values["amplitude"],
                         duration=values["duration"]))
    return values


def _signal_parameters(params, role):
    return dict(frequency=params[f"{role}_frequency"], phase=params[f"{role}_phase"],
                sample_rate=params["sample_rate"], amplitude=params["amplitude"], duration=params["duration"])


def _sequence_basis(frequency, phase, sample_rate, amplitude):
    """Canonical discrete sine/cosine coefficients, including DC and Nyquist."""
    tolerance = 64*np.finfo(float).eps
    folded = signed_alias_frequency(frequency, sample_rate)/sample_rate
    cosine_coefficient = amplitude*np.sin(phase)
    sine_coefficient = amplitude*np.cos(phase)
    if amplitude == 0:
        return "zero", 0., 0., 0.
    if abs(folded) <= tolerance or abs(abs(folded)-.5) <= tolerance:
        if abs(cosine_coefficient) <= tolerance*amplitude:
            return "zero", 0., 0., 0.
        kind = "dc" if abs(folded) <= tolerance else "nyquist"
        return kind, abs(folded), cosine_coefficient, 0.
    return "tone", abs(folded), cosine_coefficient, np.sign(folded)*sine_coefficient


def sample_sequences_match(params):
    """Test equality for every integer sample, using frequencies and phases.

    A finite collection of matching dots alone cannot establish this property.
    Canonical coefficients also handle the sine phase reversal at a reflected
    alias, and the missing sine term at DC and the Nyquist frequency.
    """
    p = _comparison_parameters(params)
    reference = _sequence_basis(p["reference_frequency"], p["reference_phase"], p["sample_rate"], p["amplitude"])
    candidate = _sequence_basis(p["candidate_frequency"], p["candidate_phase"], p["sample_rate"], p["amplitude"])
    tolerance = 64*np.finfo(float).eps
    if reference[0] != candidate[0]:
        return False
    if reference[0] == "zero":
        return True
    return bool(np.isclose(reference[1], candidate[1], atol=tolerance, rtol=tolerance)
                and np.allclose(reference[2:], candidate[2:], atol=tolerance*p["amplitude"], rtol=tolerance))


def aliasing_pause_fractions(initial, final):
    """Locate exact sample matches while only the candidate frequency changes."""
    start, end = _comparison_parameters(initial), _comparison_parameters(final)
    if any(start[key] != end[key] for key in start if key != "candidate_frequency"):
        return ()
    first, last = start["candidate_frequency"], end["candidate_frequency"]
    if first == last or start["amplitude"] == 0:
        return ()
    low, high = sorted((first, last))
    fs, reference = start["sample_rate"], start["reference_frequency"]
    # Every possible match belongs to f_c = k f_s ± f_r. Test its phase too.
    lower = int(np.floor((low-reference)/fs))-1
    upper = int(np.ceil((high+reference)/fs))+1
    if upper-lower > 1000:
        return ()
    matches = set()
    for index in range(lower, upper+1):
        candidates = [index*fs+reference, index*fs-reference]
        if _sequence_basis(reference, start["reference_phase"], fs, start["amplitude"])[0] == "zero":
            candidates.extend([index*fs, (index+.5)*fs])
        for candidate in candidates:
            if low < candidate < high and sample_sequences_match(dict(start, candidate_frequency=candidate)):
                matches.add(float((candidate-first)/(last-first)))
    return tuple(sorted(matches))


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
    """Draw a fixed reference and an independently chosen candidate on one axis."""
    p = _comparison_parameters(params)
    reference = sampled_sine(_signal_parameters(p, "reference"))
    candidate = sampled_sine(_signal_parameters(p, "candidate"))
    match = sample_sequences_match(p)
    blue, red = "#1f77b4", "#c52635"
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=reference["time"], y=reference["original"], name="Reference sine",
                            mode="lines", line=dict(color=blue, width=2.5)))
    hold_time, hold_values = reference["sample_times"], reference["samples"]
    if hold_time[-1] < p["duration"]:
        hold_time = np.r_[hold_time, p["duration"]]
        hold_values = np.r_[hold_values, hold_values[-1]]
    fig.add_trace(go.Scatter(x=hold_time, y=hold_values, mode="lines", name="Held sample voltage",
                            line=dict(shape="hv", color="#66843e", width=2)))
    difference = candidate["samples"]-reference["samples"]
    different = (np.zeros(len(difference), dtype=bool) if match else
                 np.abs(difference) > 64*np.finfo(float).eps*max(p["amplitude"], np.finfo(float).tiny))
    connector_time, connector_values = [], []
    for time, reference_value, candidate_value in zip(reference["sample_times"][different],
                                                       reference["samples"][different],
                                                       candidate["samples"][different]):
        connector_time.extend([time, time, None])
        connector_values.extend([reference_value, candidate_value, None])
    fig.add_trace(go.Scatter(x=connector_time, y=connector_values, mode="lines", name="Sample difference",
                            line=dict(color=red, width=1.5, dash="dot"), opacity=.7))
    fig.add_trace(go.Scatter(x=candidate["time"], y=candidate["original"], name="Candidate sine",
                            mode="lines", line=dict(color=red, width=4.5 if match else 1.3),
                            opacity=1. if match else .65))
    fig.add_trace(go.Scatter(x=reference["sample_times"], y=reference["samples"], mode="markers",
                            name="Reference samples", marker=dict(color=blue, size=8)))
    fig.add_trace(go.Scatter(x=candidate["sample_times"], y=candidate["samples"], mode="markers",
                            name="Candidate samples", marker=dict(color=red, symbol="circle-open", size=13,
                                                                   line=dict(color=red, width=2))))
    limit = 1.15*max(p["amplitude"], .1)
    fig.update_xaxes(range=[0, p["duration"]], title_text="Time (s)")
    fig.update_yaxes(range=[-limit, limit], title_text="Signal (V)")
    same_signal = (p["reference_frequency"] == p["candidate_frequency"]
                   and np.isclose(np.remainder(p["candidate_phase"]-p["reference_phase"]+np.pi, 2*np.pi)-np.pi,
                                  0., atol=64*np.finfo(float).eps, rtol=0.))
    status = ("Same analogue signal and samples" if same_signal else
              "Same sample sequence for every integer n" if match else "Different sample sequences")
    fig.update_layout(title=(f"Reference {p['reference_frequency']:.3g} Hz, φᵣ={np.rad2deg(p['reference_phase']):.3g}°; "
                             f"candidate {p['candidate_frequency']:.3g} Hz, φc={np.rad2deg(p['candidate_phase']):.3g}°<br>"
                             f"fₛ={p['sample_rate']:.3g} samples/s, A={p['amplitude']:.3g} V · {status}"),
                      height=650, template="plotly_white", margin=dict(l=60, r=25, t=100, b=100),
                      legend=dict(orientation="h", y=-.2), font=dict(size=15))
    return [fig]


def analogue_digital_activity():
    st.title("From an analogue sine wave to digital samples")
    st.caption("Lectures 10–13 · Aliasing, phase and the zero-order hold")
    st.info("Keep the blue reference fixed and adjust the red candidate. Find frequencies and phases "
            "that give the same voltage at every sampling instant.")
    sample_rate = st.sidebar.slider("Sampling rate fₛ (samples/s)", 10., 500., 100., 10., key="ad_sample_rate")
    reference_frequency = st.sidebar.slider("Reference frequency fᵣ (Hz)", 0., 3*sample_rate,
                                            min(70., 3*sample_rate), 1., key="ad_reference_frequency")
    candidate_frequency = st.sidebar.slider("Candidate frequency f_c (Hz)", 0., 3*sample_rate,
                                            min(20., 3*sample_rate), 1., key="ad_candidate_frequency")
    amplitude = st.sidebar.slider("Amplitude A (V)", .1, 2., 1., .1, key="ad_amplitude")
    reference_degrees = st.sidebar.slider("Reference phase φᵣ (degrees)", -180., 180., 90., 5.,
                                          key="ad_reference_phase_degrees")
    candidate_degrees = st.sidebar.slider("Candidate phase φ_c (degrees)", -180., 180., 90., 5.,
                                          key="ad_candidate_phase_degrees")
    duration = st.sidebar.slider("Signal time window (s)", .02, .5, .1, .01, key="ad_duration")
    params = dict(reference_frequency=reference_frequency, candidate_frequency=candidate_frequency,
                  sample_rate=sample_rate, amplitude=amplitude,
                  reference_phase=float(np.deg2rad(reference_degrees)),
                  candidate_phase=float(np.deg2rad(candidate_degrees)), duration=duration)
    st.latex(r"x_r(t)=A\sin(2\pi f_rt+\varphi_r),\quad "
             r"x_c(t)=A\sin(2\pi f_ct+\varphi_c),\quad T=1/f_s")
    st.latex(r"x_r[n]=A\sin(2\pi f_r n/f_s+\varphi_r),\qquad "
             r"x_c[n]=A\sin(2\pi f_c n/f_s+\varphi_c)")
    st.write(f"Reference: xᵣ(t) = {amplitude:.3g} sin(2π × {reference_frequency:.3g}t + "
             f"{params['reference_phase']:.4g}). Candidate: x_c(t) = {amplitude:.3g} sin(2π × "
             f"{candidate_frequency:.3g}t + {params['candidate_phase']:.4g}). Phases in these equations are radians.")
    if sample_sequences_match(params):
        st.success("The reference and candidate give the same sample sequence for every integer n. "
                   "The thicker red curve highlights this equality.")
    else:
        st.write("The reference and candidate give different sample sequences. Red dotted connectors "
                 "show their voltage differences at the displayed sampling instants.")
    for figure in analogue_digital_scene(params):
        plotly_chart(figure)
    st.caption("Blue filled dots mark the reference samples; red open dots mark the candidate samples. "
               "The green staircase holds the reference samples. Changing the candidate leaves the blue "
               "signal, its samples and its hold unchanged. Compare the dots at their sampling times: "
               "the continuous curves can intersect between measurements.")
    st.latex(r"f_c=f_r+kf_s,\ \varphi_c=\varphi_r\pmod{2\pi};\qquad "
             r"f_c=-f_r+kf_s,\ \varphi_c=\pi-\varphi_r\pmod{2\pi}")
    st.write("These alias relations give identical samples for all integer n. A finite time window can "
             "also show approximate agreement; that alone does not establish equality of the infinite "
             "sample sequences. At 90° phase, both signals are cosine waves, so reflected frequencies "
             "can share the same phase. A zero-phase sine requires the reflected phase to change to 180°.")
    st.write(f"Nyquist frequency: **{sample_rate/2:.4g} Hz**. General reconstruction of a signal with "
             "highest frequency f requires fₛ>2f and an analogue anti-alias filter before sampling.")
    st.latex(r"x_h(t)=x_r[n],\qquad nT\leq t<(n+1)T")
    st.caption("A zero-order hold keeps each sample voltage constant until the next sample. "
               "At a whole multiple of fₛ, the samples equal A sin(φᵣ). At DC and at the Nyquist "
               "frequency, some phases give an all-zero sequence; the equality check includes these cases.")
    if st.sidebar.button("Prepare frequency sweep", key="ad_prepare_sweep"):
        initial = dict(params, candidate_frequency=.2*sample_rate)
        final = dict(params, candidate_frequency=1.4*sample_rate)
        st.session_state["recording_snapshots_analogue_digital"] = {
            "initial": deepcopy(initial), "final": deepcopy(final)}
        st.session_state["recording_mode"] = "Record GIF"
        st.session_state["gif_duration_analogue_digital"] = 15.
    st.sidebar.caption("The prepared sweep increases the candidate from 0.2fₛ to 1.4fₛ over 15 seconds. "
                       "The reference stays fixed. Exact sample matches receive a short pause.")
    from .recording import recording_panel
    recording_panel("analogue_digital", params, renderer=analogue_digital_scene)
