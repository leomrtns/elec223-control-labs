"""The lecture-1 mass–spring–damper tuning experiment and reusable figures."""

import control as ct
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from .compat import plotly_chart
from .lecture_plots import plane, response_plot
from .teaching import stability_label
from .step_metrics import step_metrics


PID_PRESETS = {
    "P": (300., 0., 0.),
    "PI": (30., 70., 0.),
    "PD": (300., 0., 10.),
    "PID": (350., 300., 50.),
    "I": (0., 70., 0.),
    "D": (0., 0., 10.),
    "ID": (0., 70., 10.),
    "Open loop": (0., 0., 0.),
}


def active_gains(params):
    kind = params["kind"]
    if kind not in PID_PRESETS:
        raise ValueError("Choose a supported controller configuration.")
    return tuple(params[key] if term in kind and kind != "Open loop" else 0.
                 for term, key in zip("PID", ("kp", "ki", "kd")))


def _pid_coefficients(params):
    """Retain the characteristic denominator even when the reference path is zero."""
    mass, damping, stiffness = (params[k] for k in ("mass", "damping", "stiffness"))
    if mass <= 0 or stiffness <= 0 or damping < 0:
        raise ValueError("Mass and stiffness must be positive; damping must be nonnegative.")
    if params["kind"] == "Open loop":
        return [1], [mass, damping, stiffness]
    kp, ki, kd = active_gains(params)
    if ki == 0:
        return [kd, kp], [mass, damping + kd, stiffness + kp]
    return [kd, kp, ki], [mass, damping + kd, stiffness + kp, ki]


def pid_system(params):
    """Construct the proper ideal-PID reference response with no cancelled s=0."""
    return ct.tf(*_pid_coefficients(params))


def pid_characteristic_roots(params):
    """Keep the physical internal modes when a zero controller hides the plant."""
    _, denominator = _pid_coefficients(params)
    return np.roots(denominator)


def _gain_label(params):
    if params["kind"] == "Open loop":
        return "Open loop · unit force"
    kp, ki, kd = active_gains(params)
    return f"{params['kind']}: Kp={kp:.3g}, Ki={ki:.3g}, Kd={kd:.3g}"


def pid_comparisons(params):
    """Compare lecture controllers on the same physical plant and reference."""
    curves = [(_gain_label(params), params)]
    for kind in params.get("overlays", ()):
        if kind not in PID_PRESETS or kind == "Open loop":
            continue
        kp, ki, kd = PID_PRESETS[kind]
        reference = dict(params, kind=kind, kp=kp, ki=ki, kd=kd)
        curves.append(("Lecture " + _gain_label(reference), reference))
    if params.get("comparison", True) and params["kind"] != "Open loop":
        curves.append(("Open loop · unit force", dict(params, kind="Open loop")))
    return curves


def metric_text(metrics, key):
    value = metrics[key]
    if value is None:
        status_key = {"rise_time": "rise_status", "settling_time": "settling_status",
                      "overshoot": "overshoot_status"}.get(key)
        reason = metrics.get(status_key, "Undefined")
        if reason.startswith("Not confirmed"):
            return "Not confirmed"
        if reason.startswith("Not observed"):
            return "Not reached"
        return "Undefined"
    unit = " s" if key in ("rise_time", "settling_time") else " %" if key == "overshoot" else " m"
    return f"{value:.3g}{unit}"


def pid_performance(params, response):
    """Evaluate every trace on exactly the time interval displayed in the plot."""
    result = []
    for (label, model), trace in zip(pid_comparisons(params), response.data):
        metrics = step_metrics(pid_system(model), np.asarray(trace.x), np.asarray(trace.y),
                               poles=pid_characteristic_roots(model))
        if model["kind"] == "Open loop":
            # A 1 N force input is not a 1 m position-reference command.
            metrics["steady_state_error"] = None
        result.append((label, model, metrics))
    return result


def pid_scene(params):
    """Render the same numerical experiment for the app and GIF frames."""
    mode = params["kind"]
    gains = _gain_label(params)
    model = (f"m={params['mass']:g} kg, b={params['damping']:g} N s/m, "
             f"k={params['stiffness']:g} N/m")
    systems = [(label, pid_system(model)) for label, model in pid_comparisons(params)]
    response = response_plot(systems, params["horizon"])
    response.update_layout(title=f"Step response · {gains}<br>{model}", yaxis_title="Displacement amplitude q (m)")
    if mode == "Open loop":
        response.layout.shapes = ()
    roots = pid_characteristic_roots(params)
    poles = plane(roots, f"Characteristic roots · {stability_label(roots)}<br>{model}")
    metrics = pid_performance(params, response)[0][2]
    if params.get("measure_guides", True):
        final = metrics["final_value"]
        if final is not None and abs(final) > 1e-12:
            response.add_hrect(y0=final-0.02*abs(final), y1=final+0.02*abs(final),
                               fillcolor="#617b31", opacity=.12, line_width=0)
            response.add_hline(y=final, line_dash="dash", line_color="#617b31")
        if metrics["settling_time"] is not None:
            response.add_vline(x=metrics["settling_time"], line_dash="dot", line_color="#7352a2")
        if metrics["rise_time"] is not None:
            response.add_trace(go.Scatter(x=[metrics["rise_start"], metrics["rise_end"]],
                                         y=[.1*final, .9*final], mode="markers", name="10% and 90% of final",
                                         marker=dict(color="#7352a2", size=9, symbol="circle-open")))
        error = metric_text(metrics, "steady_state_error") if mode != "Open loop" else "N/A (force input)"
        # Reserve a footer for the readouts: an in-plot box can hide the lower
        # conjugate pole when derivative gain moves the roots through that area.
        poles.update_yaxes(domain=[.24, 1.])
        poles.add_annotation(x=.5, y=0., xref="paper", yref="paper", showarrow=False,
                             text=f"Rise 10–90%: {metric_text(metrics, 'rise_time')} · "
                                  f"Settle 2%: {metric_text(metrics, 'settling_time')}<br>"
                                  f"Overshoot: {metric_text(metrics, 'overshoot')} · Final error: {error}",
                             font=dict(size=11, color="#263545"), bgcolor="white")
    return [response, poles]


def pid_activity():
    st.title("Tune a mass–spring–damper controller")
    st.caption("Lectures 1–4 · Physical model, PID terms and the meaning of a feedback step")
    st.info("**Predict before moving the controls:** How does adding integral action change the final "
            "displacement? Can increasing integral gain eventually destabilise this loop?")
    kind = st.sidebar.selectbox("Control configuration", list(PID_PRESETS), index=3, key="pid_kind")
    mass = st.sidebar.slider("Mass m (kg)", 0.2, 5., 1., 0.1, key="pid_mass")
    damping = st.sidebar.slider("Damping b (N s m⁻¹)", 0., 30., 10., 0.5, key="pid_damping")
    stiffness = st.sidebar.slider("Spring stiffness k (N m⁻¹)", 1., 60., 20., 1., key="pid_stiffness")
    kp, ki, kd = PID_PRESETS[kind]
    if kind != "Open loop":
        if "P" in kind:
            kp = st.sidebar.slider("Proportional gain Kp", 0., 600., kp, 5., key=f"pid_kp_{kind}")
        if "I" in kind:
            ki = st.sidebar.slider("Integral gain Ki", 0., 600., ki, 5., key=f"pid_ki_{kind}")
        if "D" in kind:
            kd = st.sidebar.slider("Derivative gain Kd", 0., 100., kd, 1., key=f"pid_kd_{kind}")
    horizon = st.sidebar.slider("Time window (s)", 1., 20., 5., 0.5, key="pid_horizon")
    overlays = st.sidebar.multiselect("Overlay lecture controllers", [k for k in PID_PRESETS if k != "Open loop"],
                                     default=["P"], key="pid_overlays")
    st.sidebar.caption("Overlays use the lecture gains on your current mass, damping and stiffness; "
                       "your selected controller uses the gain sliders.")
    comparison = st.sidebar.toggle("Compare with open-loop force response", False, key="pid_comparison")
    measure_guides = st.sidebar.toggle("Show response measures on plots", True, key="pid_measure_guides")
    params = dict(kind=kind, mass=mass, damping=damping, stiffness=stiffness,
                  kp=kp, ki=ki, kd=kd, horizon=horizon, comparison=comparison,
                  overlays=overlays, measure_guides=measure_guides)
    st.latex(r"m\ddot q+b\dot q+kq=u,\quad P(s)=\frac{1}{ms^2+bs+k}")
    st.latex(r"e=r-q,\quad u=K_p e+K_i\int e\,dt+K_d\dot e,\quad "
             r"\frac{Q}{R}=\frac{K_ds^2+K_ps+K_i}{ms^3+(b+K_d)s^2+(k+K_p)s+K_i}")
    st.write("The states are displacement q and velocity q̇. The plant input u is force (N). "
             "In feedback, the reference r is displacement (m): Kp has units N/m, "
             "Ki has units N/(m s), and Kd has units N s/m. All responses start from rest.")
    st.caption("Feedback curves use a unit position-reference step (1 m). The open-loop comparison "
               "uses a unit force step (1 N), with final displacement 1/k. They have different input "
               "units; the comparison illustrates why feedback changes the final position.")
    figures = pid_scene(params)
    performance = pid_performance(params, figures[0])
    selected = performance[0][2]
    for column, label, key in zip(st.columns(4),
            ("Rise time (10–90%)", "Settling time (2%)", "Overshoot", "Steady-state error"),
            ("rise_time", "settling_time", "overshoot", "steady_state_error")):
        column.metric(label, "N/A (force input)" if kind == "Open loop" and key == "steady_state_error"
                      else metric_text(selected, key))
    for fig in figures:
        plotly_chart(fig, config={"displaylogo": False})
    system = pid_system(params)
    status = stability_label(pid_characteristic_roots(params))
    st.write(f"**{status}**")
    if status == "Asymptotically stable":
        final = float(ct.dcgain(system))
        st.write(f"Final displacement = {final:.4g} m." +
                 (f" Unit-reference steady-state error = {1-final:.4g} m." if kind != "Open loop" else ""))
    else:
        st.write("A finite steady-state value cannot be inferred with the final-value theorem.")
    st.dataframe([{
        "Configuration": label,
        "Input step": "1 N force" if model["kind"] == "Open loop" else "1 m reference",
        "Rise time (10–90%)": metric_text(metrics, "rise_time"),
        "Settling time (2%)": metric_text(metrics, "settling_time"),
        "Overshoot": metric_text(metrics, "overshoot"),
        "Steady-state error": "N/A (force input)" if model["kind"] == "Open loop"
                              else metric_text(metrics, "steady_state_error"),
        "Final displacement": metric_text(metrics, "final_value"),
        "Stability": metrics["status"],
    } for label, model, metrics in performance], hide_index=True)
    st.caption("Rise time is from 10% to 90% of the theoretical final displacement. Settling time is the "
               "last entry into a ±2% band about that final value, not about the 1 m reference. "
               "The green band and dashed line show that final value; the vertical dotted line marks settling. "
               "Open markers show the 10% and 90% rise crossings. "
               "Steady-state error is 1 m minus final displacement. Overshoot is the peak excess above "
               "the final displacement, as a percentage of that value, measured within the plotted window. "
               "Timing measures are numerical estimates. Extend the time window if a measure is not reached "
               "or confirmed; unstable and boundary cases have no finite steady-state measures.")
    st.write("**Try the lecture comparison:** overlay P and PD to see the effect of derivative action on "
             "damping and overshoot; compare P with PI or PID to examine steady-state error. "
             "Faster rise, smaller overshoot and shorter settling do not always improve together. "
             "D-only control cannot follow a constant position reference: its final error is 1 m.")
    st.caption("The default gains reproduce the lecture-1 P, PI, PD and PID examples for m=1, b=10, k=20. "
               "This is an ideal linear controller without actuator saturation. Ideal differentiation "
               "amplifies noise and can demand an impulse of force at a reference step; real hardware "
               "uses a derivative filter and often differentiates the measurement.")
    from .recording import recording_panel
    recording_panel("pid", params, renderer=pid_scene)
