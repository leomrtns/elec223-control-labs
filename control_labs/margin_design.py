"""Compare Bode margins while tuning lead and lag on a common plant."""

import control as ct
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from .compat import plotly_chart
from .lecture_plots import COLORS, bode
from .model import stability_margins
from .recording import recording_panel
from .teaching import controller, crossover_gain, stability_label


CROSSOVER = np.sqrt(2.)
BASELINE_GAIN = 3.**1.5
LEAD_DC = "Lead with fixed DC gain"
LEAD_CROSSOVER = "Lead at fixed crossover"
LAG_CROSSOVER = "Lag at fixed crossover"
EXPERIMENTS = (LEAD_DC, LEAD_CROSSOVER, LAG_CROSSOVER)
PLANT = ct.tf([1], [1, 3, 3, 1])
OMEGA = np.geomspace(.01, 20., 600)
BASELINE_COLOUR = "#858b94"


def margin_design(experiment, *, phi=0., ratio=1., centre=CROSSOVER, zero=.15):
    """Return the loop, controller gain and positive zero and pole corners."""
    if experiment == LAG_CROSSOVER:
        pole = zero / ratio
        shape = controller("Lag", zero, pole)
    elif experiment in (LEAD_DC, LEAD_CROSSOVER):
        sine = np.sin(np.deg2rad(phi))
        root_alpha = np.sqrt((1 - sine) / (1 + sine))
        zero, pole = centre * root_alpha, centre / root_alpha
        shape = controller("Lead", zero, pole)
    else:
        raise ValueError(f"Unknown Bode margin experiment: {experiment}")
    gain = BASELINE_GAIN if experiment == LEAD_DC else crossover_gain(PLANT, shape, CROSSOVER)
    return gain * shape * PLANT, gain, zero, pole


def _margin_values(loop):
    gm, pm, phase_cross, gain_cross = stability_margins(loop)
    return 20 * np.log10(gm), pm, phase_cross, gain_cross


def _margin_readout(label, margins, loop):
    gm_db, pm, phase_cross, gain_cross = margins
    status = stability_label(ct.poles(ct.feedback(loop)))
    error = f"{1/(1 + ct.dcgain(loop)):.3f}" if status == "Asymptotically stable" else "undefined"
    return (f"{label}   ·   PM {pm:.1f}° at {gain_cross:.3f} rad/s   ·   "
            f"GM {gm_db:.2f} dB at {phase_cross:.3f} rad/s   ·   Step error {error}")


def _draw_margins(fig, margins, *, baseline=False):
    gm_db, pm, phase_cross, gain_cross = margins
    guides = [
        (1, phase_cross, -gm_db, 0., "Gain margin", COLORS[2]),
        (2, gain_cross, -180. + pm, -180., "Phase margin", COLORS[1]),
    ]
    for row, frequency, value, reference, label, colour in guides:
        if baseline:
            colour = BASELINE_COLOUR
        else:
            # The line in the opposite panel identifies the defining crossover.
            fig.add_vline(x=frequency, line=dict(color=colour, dash="dot", width=1), row=3-row, col=1)
        fig.add_trace(go.Scatter(
            x=[frequency, frequency], y=[value, reference], name=label, mode="lines+markers",
            line=dict(color=colour, width=3, dash="dot" if baseline else "solid"),
            marker=dict(color=colour, size=6), showlegend=not baseline,
            hoverinfo="skip" if baseline else "name+x+y",
        ), row=row, col=1)


def _margin_figure(loop):
    baseline = BASELINE_GAIN * PLANT
    active_margins = _margin_values(loop)
    baseline_margins = _margin_values(baseline)
    fig = bode([("Uncompensated", baseline), ("Selected loop", loop)], OMEGA)
    for trace in fig.select_traces(selector=dict(name="Uncompensated")):
        trace.update(line=dict(color=BASELINE_COLOUR, dash="dash"))
    for trace in fig.select_traces(selector=dict(name="Selected loop")):
        trace.update(line_color=COLORS[0])
    _draw_margins(fig, baseline_margins, baseline=True)
    _draw_margins(fig, active_margins)
    title = "<br>".join([
        _margin_readout("Selected loop", active_margins, loop),
        _margin_readout("Uncompensated", baseline_margins, baseline),
    ])
    fig.update_layout(title=dict(text=title, x=.025, font=dict(size=13)), margin=dict(t=70))
    fig.update_xaxes(range=np.log10([OMEGA[0], OMEGA[-1]]))
    fig.update_yaxes(range=[-68., 38.], row=1, col=1)
    fig.update_yaxes(range=[-275., 12.], row=2, col=1)
    return fig


def margin_design_scene(parameters):
    """Render a recording frame from the independent settings."""
    loop, _, _, _ = margin_design(**parameters)
    return [_margin_figure(loop)]


def margin_design_activity():
    st.title("Bode margin design")
    st.caption("Lectures 14–16 · Lead and lag compensation · Unity negative feedback")
    st.latex(r"P(s)=\frac{1}{(s+1)^3},\qquad L_0(s)=3^{3/2}P(s),\qquad L(s)=C(s)P(s)")
    st.write("Predict what happens to the gain crossover and phase margin when you increase the maximum lead "
             "with fixed DC gain. Then repeat the sweep with crossover held at its original frequency.")
    experiment = st.sidebar.selectbox("Experiment", EXPERIMENTS, key="margin_design_experiment")
    parameters = dict(experiment=experiment)
    if experiment == LAG_CROSSOVER:
        parameters["ratio"] = st.sidebar.slider("DC gain boost z/p", 1., 8., 1., .1, key="margin_design_ratio")
        parameters["zero"] = st.sidebar.number_input("Lag zero z (rad s⁻¹)", .05, 1., .15, .01,
                                                     key="margin_design_zero")
        st.latex(r"C(s)=K\frac{s+z}{s+p},\qquad \beta=\frac{z}{p}")
    else:
        parameters["phi"] = st.sidebar.slider("Maximum lead (°)", 0., 50., 0., 1., key="margin_design_phi")
        parameters["centre"] = st.sidebar.number_input("Frequency of maximum lead (rad s⁻¹)", .6, 4.,
                                                       float(CROSSOVER), .05, format="%.6f",
                                                       key="margin_design_centre")
        st.latex(r"C(s)=K\frac{1+s/z}{1+s/p},\qquad \omega_m=\sqrt{zp}")
    if experiment == LEAD_DC:
        st.caption("The controller DC gain stays at K₀. The 0 dB crossover can move.")
    else:
        st.caption("The gain K is recalculated to hold the 0 dB crossover at √2 rad s⁻¹.")
    loop, gain, zero, pole = margin_design(**parameters)
    status = stability_label(ct.poles(ct.feedback(loop)))
    st.write(f"**{status}** · K = {gain:.4g} · Zero at −{zero:.4g} s⁻¹ · Pole at −{pole:.4g} s⁻¹")
    plotly_chart(_margin_figure(loop), config={"displaylogo": False})
    st.caption("Read phase margin at the 0 dB crossover and gain margin at the −180° crossover. "
               "Grey marks show the uncompensated margins. Step error is for a unit reference.")
    st.write("At the original crossover, find a setting with phase margin at least 50° and gain margin "
             "at least 6 dB. Then try lag and compare its unit-step error and margins.")
    recording_panel("margin_design", parameters, margin_design_scene)
