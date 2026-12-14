"""Observer-based position feedback for the Lecture 18 two-state plant."""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.signal import lsim, place_poles
import streamlit as st

from .compat import plotly_chart
from .lecture_plots import COLORS, finish
from .recording import recording_panel
from .state_space import rank_tests


A = np.array([[0., 1.], [-2., -3.]])
B = np.array([[0.], [1.]])
C = np.array([[1., 0.]])
DEFAULTS = dict(controller_rate=4., observer_rate=6., initial_position=1., initial_velocity=0., horizon=3.)


def observer_gains(controller_rate=4., observer_rate=6.):
    """Place distinct real poles one reciprocal second apart."""
    controller_poles = [-controller_rate, -controller_rate - 1]
    observer_poles = [-observer_rate, -observer_rate - 1]
    k = place_poles(A, B, controller_poles).gain_matrix
    l = place_poles(A.T, C.T, observer_poles).gain_matrix.T
    return k, l


def observer_response(params):
    """Simulate autonomous feedback on the estimate from a zero initial estimate.

    The simulation state is [x, e] with e = x - x̂. Return the time,
    true and estimated state trajectories, and the gains K and L.
    """
    values = {**DEFAULTS, **params}
    k, l = observer_gains(values["controller_rate"], values["observer_rate"])
    bk = B @ k
    # Substituting u = -K(x - e) gives a block triangular system.
    dynamics = np.block([[A - bk, bk], [np.zeros_like(A), A - l @ C]])
    initial = np.array([values["initial_position"], values["initial_velocity"]])
    time = np.linspace(0., values["horizon"], 501)
    _, _, trajectory = lsim((dynamics, np.zeros((4, 1)), np.eye(4), np.zeros((4, 1))),
                            U=0., T=time, X0=np.tile(initial, 2))
    state = trajectory[:, :2]
    return time, state, state - trajectory[:, 2:], k, l


def observer_scene(params):
    """Plot the modes of the combined system and the velocity reconstruction."""
    time, state, estimate, k, l = observer_response(params)
    pole_plot = go.Figure()
    for matrix, label, colour, symbol, size in (
        (A, "Open-loop plant", "#667085", "circle-open", 14),
        (A - B @ k, "State feedback", COLORS[0], "square-open", 11),
        (A - l @ C, "Observer error", COLORS[1], "x", 8),
    ):
        poles = np.linalg.eigvals(matrix)
        pole_plot.add_trace(go.Scatter(x=poles.real, y=poles.imag, name=label, mode="markers",
                                      marker=dict(color=colour, symbol=symbol, size=size)))
    pole_plot.add_hline(y=0., line_color="#9ca3af")
    pole_plot.add_vline(x=0., line_color="#9ca3af")
    pole_plot.update_yaxes(scaleanchor="x", scaleratio=1)
    k1, k2 = np.round(k.ravel(), 12) + 0.
    l1, l2 = np.round(l.ravel(), 12) + 0.
    gain_label = f"K = [{k1:.3g}, {k2:.3g}] · L = [{l1:.3g}, {l2:.3g}]ᵀ"
    finish(pole_plot, f"Pole placement<br>{gain_label}", "Real part (s⁻¹)", "Imaginary part (rad s⁻¹)", 480)
    pole_plot.update_layout(margin=dict(l=60, r=25, t=75, b=95))

    response = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.16)
    for values, label, row, colour, dash in (
        (state[:, 1], "True velocity", 1, COLORS[0], None),
        (estimate[:, 1], "Estimated velocity", 1, COLORS[1], "dash"),
        (state[:, 1] - estimate[:, 1], "Velocity error", 2, COLORS[2], None),
    ):
        response.add_trace(go.Scatter(x=time, y=values, name=label, mode="lines",
                                     line=dict(color=colour, dash=dash, width=3)), row=row, col=1)
    response.add_hline(y=0., line_dash="dot", line_color="#9ca3af", row=2, col=1)
    response.update_xaxes(title_text="Time (s)", row=2, col=1)
    response.update_yaxes(title_text="Velocity", row=1, col=1)
    response.update_yaxes(title_text="Velocity error", row=2, col=1)
    initial = f"x(0) = [{state[0, 0]:g}, {state[0, 1]:g}]ᵀ · Initial estimate zero"
    response.update_layout(title=f"Velocity reconstruction<br>{initial}", template="plotly_white", height=480,
                           margin=dict(l=60, r=25, t=75, b=95), font=dict(size=15),
                           legend=dict(orientation="h", y=-0.24))
    return [pole_plot, response]


def observer_activity():
    st.title("Observer and state feedback")
    st.caption("Lecture 18 · Position measurement · Regulation to zero")
    st.latex(r"\dot x=Ax+Bu,\quad y=x_1,\quad x_2=\dot x_1,\quad"
             r"A=\begin{bmatrix}0&1\\-2&-3\end{bmatrix},\quad B=\begin{bmatrix}0\\1\end{bmatrix}")
    st.latex(r"u=-K\hat x,\qquad \dot{\hat x}=A\hat x+Bu+L(y-C\hat x),\qquad C=[1\ \ 0]")
    controllability, observability = rank_tests(A, B, C)
    st.write(f"Controllability rank **{np.linalg.matrix_rank(controllability)}/2** · "
             f"Observability rank **{np.linalg.matrix_rank(observability)}/2**")
    st.write("Predict how moving the observer poles left affects the time it takes to estimate velocity. "
             "Keep the controller poles fixed for the comparison.")
    params = dict(
        controller_rate=st.sidebar.slider("Controller pole rate (s⁻¹)", 1., 8., DEFAULTS["controller_rate"], .25,
                                          help="Pole pair: −rate and −(rate + 1).", key="observer_controller_rate"),
        observer_rate=st.sidebar.slider("Observer pole rate (s⁻¹)", 1., 12., DEFAULTS["observer_rate"], .25,
                                        help="Pole pair: −rate and −(rate + 1).", key="observer_rate"),
        initial_position=st.sidebar.slider("Initial position", -2., 2., DEFAULTS["initial_position"], .1,
                                           key="observer_initial_position"),
        initial_velocity=st.sidebar.slider("Initial velocity", -3., 3., DEFAULTS["initial_velocity"], .1,
                                           key="observer_initial_velocity"),
        horizon=st.sidebar.slider("Time window (s)", 1., 8., DEFAULTS["horizon"], .5,
                                  key="observer_horizon"),
    )
    for column, figure in zip(st.columns(2), observer_scene(params)):
        with column:
            plotly_chart(figure, config={"displaylogo": False})
    st.latex(r"e=x-\hat x,\qquad \dot e=(A-LC)e,\qquad \dot x=(A-BK)x+BKe")
    st.caption("The error dynamics depend on the observer poles. The plant still feels the estimation error "
               "through the control input, so changing the observer can change the true velocity transient.")
    recording_panel("observer", params, renderer=observer_scene)
