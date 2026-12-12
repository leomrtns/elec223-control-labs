"""Compare lead and lag compensation with PI and filtered PID on one plant."""

import control as ct
import numpy as np
import streamlit as st

from .compat import plotly_chart
from .lecture_plots import bode, response_plot
from .step_metrics import step_metrics
COMPARISON_VIEW = "With P and PI/PID"
SOLO_VIEW = "Compensator only"


DEFAULT_PARAMETERS = dict(family="Lead", view=COMPARISON_VIEW, mass=1., damping=10., stiffness=20., gain=300.,
                          phi=30., centre=10., comparator="PID", kp=350., ki=300., kd=50.,
                          filter_time=.02, horizon=1.)


def _number(value, label, minimum=0., strict=False):
    value = float(value)
    if not np.isfinite(value) or value < minimum or (strict and value == minimum):
        relationship = "greater than" if strict else "at least"
        raise ValueError(f"{label} must be finite and {relationship} {minimum:g}.")
    return value


def lead_lag_plant(params):
    """The displacement/force plant used by every controller in the comparison."""
    mass = _number(params.get("mass", 1.), "Mass", strict=True)
    damping = _number(params.get("damping", 10.), "Damping")
    stiffness = _number(params.get("stiffness", 20.), "Stiffness", strict=True)
    return ct.tf([1.], [mass, damping, stiffness])


def lead_lag_controller(params):
    """Return the selected controller and its physical corners/normalisation."""
    gain = _number(params.get("gain", 300.), "Gain", strict=True)
    family = params.get("family", "Lead")
    if family == "Lead":
        phi = _number(params.get("phi", 30.), "Maximum phase lead", strict=True)
        if phi >= 90:
            raise ValueError("Maximum phase lead must be below 90 degrees.")
        centre = _number(params.get("centre", 10.), "Lead centre frequency", strict=True)
        alpha = (1 - np.sin(np.deg2rad(phi)))/(1 + np.sin(np.deg2rad(phi)))
        zero, pole = centre*np.sqrt(alpha), centre/np.sqrt(alpha)
        controller = gain*ct.tf([1/zero, 1.], [1/pole, 1.])
        details = dict(zero=zero, pole=pole, dc_gain=gain, high_frequency_gain=gain*pole/zero,
                       equivalent_kp=gain, equivalent_kd=gain*(1/zero - 1/pole),
                       equivalent_filter_time=1/pole)
    elif family == "Lag":
        zero = _number(params.get("zero", .2), "Lag zero", strict=True)
        ratio = _number(params.get("ratio", 10.), "Lag DC boost", minimum=1., strict=True)
        pole = zero/ratio
        controller = gain*ct.tf([1., zero], [1., pole])
        details = dict(zero=zero, pole=pole, dc_gain=gain*ratio, high_frequency_gain=gain,
                       equivalent_kp=gain, leaky_integral_gain=gain*(zero - pole),
                       leakage_rate=pole)
    else:
        raise ValueError("Choose Lead or Lag compensation.")
    return controller, details


def filtered_pid_controller(kp, ki, kd, filter_time):
    """Use active terms only, retaining the actual controller state dimension."""
    kp, ki, kd = (_number(value, label) for value, label in
                  ((kp, "Proportional gain"), (ki, "Integral gain"), (kd, "Derivative gain")))
    filter_time = _number(filter_time, "Derivative filter time", strict=True)
    controller = ct.tf([kp], [1.])
    if ki > 0:
        controller += ct.tf([ki], [1., 0.])
    if kd > 0:
        controller += ct.tf([kd, 0.], [filter_time, 1.])
    return controller


def _closed_model(label, controller, plant):
    # Keep the full characteristic polynomial when the reference path is zero.
    numerator = np.polymul(controller.num[0][0], plant.num[0][0])
    denominator = np.polymul(controller.den[0][0], plant.den[0][0])
    characteristic = np.polyadd(denominator, numerator)
    return dict(label=label, controller=controller, system=ct.feedback(controller*plant, 1., sign=-1),
                poles=np.roots(characteristic), controller_order=len(controller.den[0][0]) - 1,
                closed_loop_order=len(characteristic) - 1)


def lead_lag_models(params):
    """Return the selected curves, all using the same physical plant."""
    plant = lead_lag_plant(params)
    selected, details = lead_lag_controller(params)
    gain, family = params.get("gain", 300.), params.get("family", "Lead")
    label = f"{family}: K={gain:g}, z={details['zero']:.3g}, p={details['pole']:.3g}"
    selected_model = _closed_model(label, selected, plant)
    view = params.get("view", COMPARISON_VIEW)
    if view == SOLO_VIEW:
        return [selected_model]
    if view != COMPARISON_VIEW:
        raise ValueError("Choose a supported comparison view.")
    comparator = params.get("comparator", "PID")
    if comparator not in ("PI", "PID"):
        raise ValueError("Choose a PI or PID comparison.")
    kp = params.get("kp", 30. if comparator == "PI" else 350.)
    ki = params.get("ki", 70. if comparator == "PI" else 300.)
    kd = params.get("kd", 50.) if comparator == "PID" else 0.
    filter_time = params.get("filter_time", .02)
    reference = filtered_pid_controller(kp, ki, kd, filter_time)
    reference_label = f"PI: Kp={kp:g}, Ki={ki:g}" if comparator == "PI" else (
        f"PIDf: Kp={kp:g}, Ki={ki:g}, Kd={kd:g}, Tf={filter_time:g} s")
    return [selected_model,
            _closed_model(f"P baseline: Kp={gain:g}", ct.tf([gain], [1.]), plant),
            _closed_model(reference_label, reference, plant)]


def _physical_horizon(params):
    default = 12. if params.get("family", "Lead") == "Lag" else 1.
    return _number(params.get("horizon", default), "Time window", strict=True)


def lead_lag_performance(params, response=None):
    """Evaluate complete internal stability and metrics on the displayed grid."""
    models = lead_lag_models(params)
    if response is None:
        response = response_plot([(model["label"], model["system"]) for model in models],
                                 _physical_horizon(params))
    rows = []
    for model, trace in zip(models, response.data):
        metrics = step_metrics(model["system"], np.asarray(trace.x), np.asarray(trace.y), poles=model["poles"])
        rows.append(dict(model=model, metrics=metrics))
    return rows


def _metric_text(metrics, key):
    if metrics[key] is not None:
        return f"{metrics[key]:.4g}"
    reason = metrics.get(dict(rise_time="rise_status", settling_time="settling_status",
                              overshoot="overshoot_status").get(key, ""), "Undefined")
    if reason.startswith("Not confirmed"):
        return "Not confirmed"
    if reason.startswith("Not observed"):
        return "Not reached"
    return "Undefined"


def lead_lag_scene(params):
    """Pure figures with recalculated plant and controllers for every GIF frame."""
    models = lead_lag_models(params)
    _, details = lead_lag_controller(params)
    horizon = _physical_horizon(params)
    response = response_plot([(model["label"], model["system"]) for model in models], horizon)
    mass, damping, stiffness = (params.get(key, default) for key, default in
                                (("mass", 1.), ("damping", 10.), ("stiffness", 20.)))
    response.update_layout(title=f"1 m reference · m={mass:g} kg, b={damping:g} N s/m, k={stiffness:g} N/m",
                           yaxis_title="Displacement q (m)")
    performance = lead_lag_performance(params, response)
    summaries = []
    for row in performance:
        metrics = row["metrics"]
        family = row["model"]["label"].split(":")[0]
        summaries.append(f"{family}: {metrics['status']} · tr={_metric_text(metrics, 'rise_time')} s · "
                         f"ts={_metric_text(metrics, 'settling_time')} s · "
                         f"OS={_metric_text(metrics, 'overshoot')}% · e∞={_metric_text(metrics, 'steady_state_error')} m")
    response.update_yaxes(domain=[.12 if len(models) == 1 else .25, 1.])
    response.add_annotation(x=.5, y=.02, xref="paper", yref="paper", showarrow=False,
                            text="<br>".join(summaries), font=dict(size=10, color="#263545"), bgcolor="white")
    cutoffs = [details["zero"], details["pole"]]
    if params.get("view", COMPARISON_VIEW) == COMPARISON_VIEW:
        if params.get("comparator", "PID") == "PID" and params.get("kd", 50.) > 0:
            cutoffs.append(1/params.get("filter_time", .02))
        kp, ki = params.get("kp", 350.), params.get("ki", 300.)
        if kp > 0 and ki > 0:
            cutoffs.append(ki/kp)
    omega = np.geomspace(min(.01, min(cutoffs)/20), max(1000., max(cutoffs)*20), 1000)
    active = [(model["label"], model["controller"]) for model in models if np.any(model["controller"].num[0][0])]
    frequency = bode(active, omega)
    frequency.update_layout(title=f"Controller frequency responses · z={details['zero']:.3g}, p={details['pole']:.3g} rad/s",
                            margin_t=70)
    if len(active) != len(models):
        frequency.add_annotation(x=.5, y=1.08, xref="paper", yref="paper", showarrow=False,
                                 text="Zero reference controller: magnitude 0 (−∞ dB), phase undefined",
                                 font=dict(size=11))
    metadata = dict(reference=1., zero_initial_state=True, view=params.get("view", COMPARISON_VIEW), models=[
        dict(label=model["label"], controller_order=model["controller_order"],
             closed_loop_order=model["closed_loop_order"],
             characteristic_roots=[f"{root.real:.6g}{root.imag:+.6g}j" for root in model["poles"]])
        for model in models])
    response.update_layout(meta=metadata)
    frequency.update_layout(meta=metadata)
    return [response, frequency]


def lead_lag_activity():
    family = st.sidebar.selectbox("Compensator family", ["Lead", "Lag"], key="ll_family")
    view = st.sidebar.selectbox("Comparison view", [COMPARISON_VIEW, SOLO_VIEW], key="ll_view")
    params = dict(family=family, view=view)
    st.title("Lead and lag compensation alongside PI and PID" if view == COMPARISON_VIEW else f"{family} compensation")
    st.caption("Lectures 9 and 14–16 · One physical plant, one position reference, explicit controller normalisation")
    params["mass"] = st.sidebar.slider("Mass m (kg)", .2, 5., 1., .1, key="ll_mass")
    params["damping"] = st.sidebar.slider("Damping b (N s m⁻¹)", 0., 30., 10., .5, key="ll_damping")
    params["stiffness"] = st.sidebar.slider("Stiffness k (N m⁻¹)", 1., 60., 20., 1., key="ll_stiffness")
    params["gain"] = st.sidebar.slider("Compensator scalar K", .1, 600., 300., .1, key="ll_gain")
    if family == "Lead":
        params["phi"] = st.sidebar.slider("Maximum lead (°)", 5., 70., 30., 1., key="ll_phi")
        params["centre"] = st.sidebar.slider("Frequency of maximum lead (rad s⁻¹)", .1, 100., 10., .1,
                                               key="ll_centre")
    else:
        params["zero"] = st.sidebar.number_input("Lag zero z (rad s⁻¹)", .01, 20., .2, .01, key="ll_zero")
        params["ratio"] = st.sidebar.slider("Lag DC boost z/p", 1.1, 30., 10., .1, key="ll_ratio")
    if view == COMPARISON_VIEW:
        comparator = st.sidebar.selectbox("Reference controller", ["PI", "PID"], index=1, key="ll_comparator")
        params["comparator"] = comparator
        kp, ki, kd = (30., 70., 0.) if comparator == "PI" else (350., 300., 50.)
        params["kp"] = st.sidebar.slider("Reference proportional gain Kp", 0., 600., kp, 5., key=f"ll_kp_{comparator}")
        params["ki"] = st.sidebar.slider("Reference integral gain Ki", 0., 600., ki, 5., key=f"ll_ki_{comparator}")
        params["kd"] = st.sidebar.slider("Reference derivative gain Kd", 0., 100., kd, 1., key="ll_kd_PID") if comparator == "PID" else 0.
        params["filter_time"] = st.sidebar.number_input("Derivative filter Tf (s)", .001, 1., .02, .001,
                                                       key="ll_filter_time") if comparator == "PID" else .02
    params["horizon"] = st.sidebar.slider("Physical response window (s)", 1., 30.,
                                          1. if family == "Lead" else 12., .5, key=f"ll_horizon_{family}")
    _, details = lead_lag_controller(params)
    st.latex(r"m\ddot q+b\dot q+kq=u,\quad P(s)=\frac{1}{ms^2+bs+k},\quad e=r-q,\quad T=\frac{CP}{1+CP}")
    st.write("The input is a 1 m position-reference step from rest. Every curve uses the same mass, damping and spring. "
             "The plant input is force in N. Controller gains map position error in m to force, with the time units "
             "introduced by integral and derivative action.")
    if family == "Lead":
        st.latex(r"C_{lead}=K\frac{1+s/z}{1+s/p}=K+K\left(\frac1z-\frac1p\right)\frac{s}{1+s/p},\quad z<p")
        st.latex(r"\alpha=\frac{1-\sin\phi_{max}}{1+\sin\phi_{max}},\quad "
                 r"z=\omega_m\sqrt{\alpha},\quad p=\omega_m/\sqrt{\alpha}")
        st.write(f"Lead has DC gain K={details['dc_gain']:.4g} and high-frequency gain {details['high_frequency_gain']:.4g}. "
                 f"Its exact filtered-PD equivalent has Kp={details['equivalent_kp']:.4g}, "
                 f"Kd={details['equivalent_kd']:.4g} N s/m and Tf={details['equivalent_filter_time']:.4g} s.")
    else:
        st.latex(r"C_{lag}=K\frac{s+z}{s+p}=K+\frac{K(z-p)}{s+p},\quad p<z")
        st.write(f"Lag has high-frequency gain K={details['high_frequency_gain']:.4g} and finite DC gain "
                 f"{details['dc_gain']:.4g}. The added leaky-integral coefficient is "
                 f"K(z−p)={details['leaky_integral_gain']:.4g}, with leakage rate p={details['pole']:.4g} s⁻¹.")
    st.write(f"The selected zero is at −{details['zero']:.4g} s⁻¹ and its pole at −{details['pole']:.4g} s⁻¹. "
             "Lead and lag have finite DC gain and retain a finite type-0 step error for this plant.")
    if view == COMPARISON_VIEW:
        st.write("The P baseline uses the same scalar K. The PI/PID gains are entered independently as the stated "
                 "lecture comparison; these settings preserve each controller's normalisation.")
        st.latex(r"C_{PID_f}=K_p+\frac{K_i}{s}+\frac{K_ds}{1+T_fs}")
        st.caption("Kp has units N/m, Ki has units N/(m s), Kd has units N s/m and Tf is in seconds. "
                   "Filtered derivative acts on error. Positive integral gain adds a pole at the origin. "
                   "A stable loop with active integral action has zero ideal constant-reference error. "
                   "Inactive controller terms add no states.")
    st.caption("The lead centre and positive pole/zero corner frequencies are in rad/s. "
               "The compensator-only view shows the selected lead or lag response and its controller frequency response.")
    figures = lead_lag_scene(params)
    for figure in figures:
        plotly_chart(figure, config={"displaylogo": False})
    records = []
    for row in lead_lag_performance(params, figures[0]):
        model, metrics = row["model"], row["metrics"]
        records.append({"Controller": model["label"], "Stability": metrics["status"],
                        "Final q (m)": _metric_text(metrics, "final_value"),
                        "Rise 10–90% (s)": _metric_text(metrics, "rise_time"),
                        "Settle 2% (s)": _metric_text(metrics, "settling_time"),
                        "Observed overshoot (%)": _metric_text(metrics, "overshoot"),
                        "Final error (m)": _metric_text(metrics, "steady_state_error"),
                        "Controller states": model["controller_order"], "Closed-loop order": model["closed_loop_order"],
                        "Characteristic roots": ", ".join(f"{root.real:.4g}{root.imag:+.4g}j" for root in model["poles"])})
    st.dataframe(records, hide_index=True)
    st.caption("Rise and settling use each response's theoretical final displacement and its 2% band. The finite "
               "physical window can leave a measure Not reached or Not confirmed. The observed peak is limited "
               "by this window. Stability uses the complete characteristic polynomial. Controller frequency "
               "responses show the actual C(s) used in the feedback calculation.")
    from .recording import recording_panel
    recording_panel("lead_lag", params, renderer=lead_lag_scene)
    return params
