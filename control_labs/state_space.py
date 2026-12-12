"""State-space experiments from Lectures 17–18, including nonzero initial states."""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.signal import lsim
import streamlit as st

from .compat import plotly_chart
from .lecture_plots import COLORS, plane
from .teaching import stability_label


def state_space_model(params):
    """Return the two-state realisation, retaining modes hidden from its output."""
    if params["model"] == "Mass–spring–damper":
        mass = params["mass"]
        if mass <= 0:
            raise ValueError("Mass must be positive.")
        a = np.array([[0., 1.], [-params["stiffness"]/mass, -params["damping"]/mass]])
        b = np.array([[0.], [1./mass]])
        c = np.array([[1., 0.]])
    elif params["model"] == "Hidden mode":
        a = np.diag([-1., params["hidden_rate"]])
        b = np.array([[1.], [params["input_coupling"]]])
        c = np.array([[1., params["output_coupling"]]])
    else:
        raise ValueError("Unknown state-space model.")
    return a, b, c, np.zeros((1, 1))


def rank_tests(a, b, c):
    """Controllability and observability matrices for the complete realisation."""
    n = a.shape[0]
    controllability = np.column_stack([np.linalg.matrix_power(a, i) @ b for i in range(n)])
    observability = np.vstack([c @ np.linalg.matrix_power(a, i) for i in range(n)])
    return controllability, observability


def state_space_response(params):
    """Constant-input response with the specified physical initial condition."""
    a, b, c, d = state_space_model(params)
    time = np.linspace(0., params["horizon"], 501)
    initial = [params["x1_initial"], params["x2_initial"]]
    _, output, states = lsim((a, b, c, d), U=np.full(time.shape, params["force"]),
                             T=time, X0=initial)
    return time, np.asarray(output), np.asarray(states)


def state_space_scene(params):
    """Pure Plotly renderer shared by the live activity and GIF recording."""
    a, b, c, _ = state_space_model(params)
    time, output, states = state_space_response(params)
    physical = params["model"] == "Mass–spring–damper"
    initial = f"x₁(0)={params['x1_initial']:g}, x₂(0)={params['x2_initial']:g}"
    if physical:
        values = (f"m={params['mass']:g} kg, b={params['damping']:g} N s/m, "
                  f"k={params['stiffness']:g} N/m")
        inputs = f"u={params['force']:g} N; {initial}"
    else:
        values = (f"λ₂={params['hidden_rate']:g} s⁻¹, B₂={params['input_coupling']:g}, "
                  f"C₂={params['output_coupling']:g}")
        inputs = f"u={params['force']:g}; {initial}"
    poles = np.linalg.eigvals(a)
    pole_plot = plane(poles, f"Internal eigenvalues · {stability_label(poles)}<br><sup>{values}</sup>")
    controllability, observability = rank_tests(a, b, c)
    pole_plot.add_annotation(x=0.01, y=0.97, xref="paper", yref="paper", showarrow=False,
                            xanchor="left", text=(f"rank 𝒞 = {np.linalg.matrix_rank(controllability)}/2; "
                                                   f"rank 𝒪 = {np.linalg.matrix_rank(observability)}/2"))
    # Separate axes keep a growing hidden state from obscuring the measured output.
    response = make_subplots(rows=2, cols=1, shared_xaxes=True,
                             vertical_spacing=0.16,
                             subplot_titles=("Measured output and first state", "Second state"))
    for values_y, name, row, colour, dash in [
        (states[:, 0], "x₁ = displacement" if physical else "x₁", 1, COLORS[0], None),
        (output, "Measured output y", 1, COLORS[1], "dash"),
        (states[:, 1], "x₂ = velocity" if physical else "x₂ (may be hidden)", 2, COLORS[2], None),
    ]:
        response.add_trace(go.Scatter(x=time, y=values_y, name=name, mode="lines",
                                     line=dict(color=colour, dash=dash, width=3)), row=row, col=1)
    response.update_xaxes(title_text="Time (s)", row=2, col=1)
    response.update_yaxes(title_text="Displacement (m)" if physical else "Output / state x₁", row=1, col=1)
    response.update_yaxes(title_text="Velocity (m/s)" if physical else "State x₂", row=2, col=1)
    response.update_layout(title=f"State response · {values}<br><sup>{inputs}</sup>",
                           template="plotly_white", height=600,
                           margin=dict(l=65, r=25, t=110, b=80), font=dict(size=15),
                           legend=dict(orientation="h", y=-0.18))
    return [pole_plot, response]


def _matrix_latex(matrix):
    return r"\begin{bmatrix}" + r"\\".join(
        "&".join(f"{value:.4g}" for value in row) for row in matrix) + r"\end{bmatrix}"


def state_space_activity():
    st.title("State-space: what the sensor cannot see")
    st.caption("Lectures 4, 17–18 · Initial conditions, internal modes, controllability and observability")
    st.info("**Predict before moving the controls:** can the output look stable while an internal state grows?")
    model = st.sidebar.selectbox("State-space experiment", ["Mass–spring–damper", "Hidden mode"], key="ss_model")
    params = {"model": model}
    if model == "Mass–spring–damper":
        params["mass"] = st.sidebar.slider("Mass m (kg)", 0.25, 5., 1., 0.25, key="ss_mass")
        params["damping"] = st.sidebar.slider("Damping b (N s m⁻¹)", 0., 20., 10., 0.25, key="ss_damping")
        params["stiffness"] = st.sidebar.slider("Stiffness k (N m⁻¹)", 0.5, 40., 20., 0.5, key="ss_stiffness")
        st.latex(r"m\ddot q+b\dot q+kq=u,\qquad x_1=q,\quad x_2=\dot q,\quad y=q")
        st.caption("The input is a constant force applied from t=0. Initial displacement and velocity "
                   "are independent of that input. A transfer-function step response assumes zero initial state.")
        labels = ("Initial displacement q(0) (m)", "Initial velocity q̇(0) (m s⁻¹)", "Constant force u (N)")
        defaults = (0.5, 0., 1.)
    else:
        params["hidden_rate"] = st.sidebar.slider("Second eigenvalue λ₂ (s⁻¹)", -3., 2., 2., 0.1, key="ss_hidden_rate")
        params["input_coupling"] = st.sidebar.slider("Input coupling B₂", 0., 1., 0., 0.25, key="ss_input_coupling")
        params["output_coupling"] = st.sidebar.slider("Sensor coupling C₂", 0., 1., 0., 0.25, key="ss_output_coupling")
        st.latex(r"A=\mathrm{diag}(-1,\lambda_2),\quad B=[1\ B_2]^T,\quad C=[1\ C_2],\quad D=0")
        st.caption("The states in this abstract model have arbitrary consistent units. At B₂=C₂=0, "
                   "G(s)=1/(s+1) hides the second mode. With u=0, x₂(t)=x₂(0)e^{λ₂t}; "
                   "a positive λ₂ means internal instability even when the output decays.")
        labels = ("Initial state x₁(0)", "Initial state x₂(0)", "Constant input u")
        defaults = (0., 1., 1.)
    params["x1_initial"] = st.sidebar.slider(labels[0], -2., 2., defaults[0], 0.1, key="ss_x1_initial")
    params["x2_initial"] = st.sidebar.slider(labels[1], -3., 3., defaults[1], 0.1, key="ss_x2_initial")
    params["force"] = st.sidebar.slider(labels[2], -3., 3., defaults[2], 0.1, key="ss_force")
    params["horizon"] = st.sidebar.slider("State response time window (s)", 1., 10., 4., 0.5, key="ss_horizon")
    a, b, c, d = state_space_model(params)
    st.latex(r"\dot x=Ax+Bu,\qquad y=Cx+Du")
    st.latex("A=" + _matrix_latex(a) + r",\quad B=" + _matrix_latex(b)
             + r",\quad C=" + _matrix_latex(c) + r",\quad D=0")
    st.latex(r"\mathcal C=[B\ AB],\qquad\mathcal O=\begin{bmatrix}C\\CA\end{bmatrix}")
    controllability, observability = rank_tests(a, b, c)
    st.write(f"Controllability rank: **{np.linalg.matrix_rank(controllability)}/2**; "
             f"observability rank: **{np.linalg.matrix_rank(observability)}/2**. "
             "Full rank two is required for each property.")
    for figure in state_space_scene(params):
        plotly_chart(figure, config={"displaylogo": False})
    if model == "Hidden mode":
        st.write("Try B₂=1 and then C₂=1 to connect the second mode to the input and sensor. "
                 "If λ₂=−1, both states have the same decay rate; with this single input and output, "
                 "the rank remains one even when both couplings are nonzero.")
    else:
        st.write("Reduce damping to zero to cross from decay to sustained oscillation; "
                 "increase stiffness or reduce mass to move the natural frequency. "
                 "Use a nonzero initial velocity with zero force to examine the free response.")
    if st.toggle("Reveal state-space interpretation", key="ss_reveal"):
        st.write("Eigenvalues describe the complete internal model. A transfer function retains only "
                 "modes reached by its input and seen by its output. Controllability concerns reachability "
                 "of every state; observability concerns reconstruction from output history. "
                 "The initial-state response can expose dynamics absent from the transfer function.")
    from .recording import recording_panel
    recording_panel("state_space", params, renderer=state_space_scene)
    return params
