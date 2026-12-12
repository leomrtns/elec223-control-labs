"""The lecture-1 mass–spring–damper tuning experiment and reusable figures."""

import control as ct
import numpy as np
import streamlit as st

from .compat import plotly_chart
from .lecture_plots import plane, response_plot
from .teaching import stability_label


PID_PRESETS = {
    "P": (300., 0., 0.),
    "PI": (30., 70., 0.),
    "PD": (300., 0., 10.),
    "PID": (350., 300., 50.),
    "Open loop": (0., 0., 0.),
}


def _pid_coefficients(params):
    """Retain the characteristic denominator even when the reference path is zero."""
    mass, damping, stiffness = (params[k] for k in ("mass", "damping", "stiffness"))
    if mass <= 0 or stiffness <= 0 or damping < 0:
        raise ValueError("Mass and stiffness must be positive; damping must be nonnegative.")
    if params["kind"] == "Open loop":
        return [1], [mass, damping, stiffness]
    kp, ki, kd = (params[k] for k in ("kp", "ki", "kd"))
    kind = params["kind"]
    if kind in ("P", "PD"):
        ki = 0.
    if kind in ("P", "PI"):
        kd = 0.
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


def pid_scene(params):
    """Render the same numerical experiment for the app and GIF frames."""
    system = pid_system(params)
    mode = params["kind"]
    gains = "Open loop · unit force" if mode == "Open loop" else (
        f"{mode}: Kp={params['kp']:g}, Ki={params['ki']:g}, Kd={params['kd']:g}")
    model = (f"m={params['mass']:g} kg, b={params['damping']:g} N s/m, "
             f"k={params['stiffness']:g} N/m")
    systems = [(gains, system)]
    if params.get("comparison", True) and mode != "Open loop":
        systems.append(("Open loop · unit force", ct.tf([1],
                       [params['mass'], params['damping'], params['stiffness']])))
    response = response_plot(systems, params["horizon"])
    response.update_layout(title=f"Displacement q(t) · {gains}<br>{model}", yaxis_title="Displacement q (m)")
    poles = plane(pid_characteristic_roots(params), f"Characteristic roots · {gains}<br>{model}")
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
        kp = st.sidebar.slider("Proportional gain Kp", 0., 600., kp, 5., key=f"pid_kp_{kind}")
        if kind in ("PI", "PID"):
            ki = st.sidebar.slider("Integral gain Ki", 0., 600., ki, 5., key=f"pid_ki_{kind}")
        if kind in ("PD", "PID"):
            kd = st.sidebar.slider("Derivative gain Kd", 0., 100., kd, 1., key=f"pid_kd_{kind}")
    horizon = st.sidebar.slider("Time window (s)", 1., 20., 5., 0.5, key="pid_horizon")
    comparison = st.sidebar.toggle("Compare with open-loop force response", True, key="pid_comparison")
    params = dict(kind=kind, mass=mass, damping=damping, stiffness=stiffness,
                  kp=kp, ki=ki, kd=kd, horizon=horizon, comparison=comparison)
    st.latex(r"m\ddot q+b\dot q+kq=u,\quad P(s)=\frac{1}{ms^2+bs+k}")
    st.latex(r"e=r-q,\quad u=K_p e+K_i\int e\,dt+K_d\dot e,\quad "
             r"\frac{Q}{R}=\frac{K_ds^2+K_ps+K_i}{ms^3+(b+K_d)s^2+(k+K_p)s+K_i}")
    st.write("The states are displacement q and velocity q̇. The plant input u is force (N). "
             "In feedback, the reference r is displacement (m): Kp has units N/m, "
             "Ki has units N/(m s), and Kd has units N s/m. All responses start from rest.")
    st.caption("Feedback curves use a unit position-reference step (1 m). The open-loop comparison "
               "uses a unit force step (1 N), with final displacement 1/k. They have different input "
               "units; the comparison illustrates why feedback changes the final position.")
    for fig in pid_scene(params):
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
    st.caption("The default gains reproduce the lecture-1 P, PI, PD and PID examples for m=1, b=10, k=20. "
               "This is an ideal linear controller without actuator saturation. Ideal differentiation "
               "amplifies noise and can demand an impulse of force at a reference step; real hardware "
               "uses a derivative filter and often differentiates the measurement.")
    from .recording import recording_panel
    recording_panel("pid", params, renderer=pid_scene)
