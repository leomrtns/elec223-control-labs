"""Lecture activities: predict, change one quantity, then interpret linked plots."""

import control as ct
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from .compat import plotly_chart
from .recording import recording_panel
from .lecture_plots import COLORS, bode, finish, line, plane, response_plot, sampled_mode_plot
from .model import frequency_response
from .teaching import (LOCUS_EXAMPLES, alias_frequency, characteristic_roots, controller,
                       crossover_gain, discrete_pole, second_order, stability_label)


def chart(fig):
    plotly_chart(fig, config={"displaylogo": False})


def prediction(question, explanation, key):
    st.info("**Predict before moving the controls:** " + question)
    if st.toggle("Reveal interpretation", key=key):
        st.write(explanation)


def poles_activity():
    st.title("From poles to response shape")
    st.caption("Lectures 5–7 · Same natural frequency, same damping ratio, same exponential window")
    prediction("If the real part stays fixed but the imaginary part increases, what changes in the response?",
               "The exponential decay rate stays fixed. Oscillations become faster. For the standard "
               "second-order step response, the envelope amplitude also depends on the damping ratio.", "poles_reveal")
    family = st.sidebar.selectbox("Model", ["Second order", "First order"], key="poles_family")
    if family == "First order":
        a = st.sidebar.slider("a in G(s)=1/(s+a)", -2., 4., 1., 0.1, key="poles_a")
        horizon = st.sidebar.slider("Time window (s)", 1., 15., 6., key="poles_first_horizon")
        system = ct.tf([1], [1, a])
        st.latex(rf"G(s)=\frac{{1}}{{s+({a:g})}},\qquad p={-a:g}")
        left, right = st.columns(2)
        with left:
            chart(plane(ct.poles(system)))
        with right:
            chart(response_plot([("Output", system)], horizon))
        st.write("Asymptotically stable" if a > 0 else
                 "Integrator: a step gives a ramp." if a == 0 else "Unstable: the exponential grows.")
        if a > 0:
            st.write(f"Time constant τ = {1/a:.3g} s; final output = {1/a:.3g}.")
        st.caption("a is a decay rate in s⁻¹; the pole is −a. The numerator is fixed at 1, so changing a changes both the time constant and DC gain.")
        recording_panel("poles", dict(family=family, a=a, horizon=horizon))
        return
    constraint = st.sidebar.selectbox("Comparison", ["Same natural frequency", "Same damping ratio", "Same real part"], key="poles_constraint")
    zeta_max = 0.95 if constraint == "Same real part" else 2.
    zeta = st.sidebar.slider("Damping ratio ζ", 0., zeta_max, 0.4, 0.05, key="poles_zeta")
    omega = st.sidebar.slider("Natural frequency ωₙ (rad s⁻¹)", 0.5, 5., 2., 0.1, key="poles_omega")
    comparison = st.sidebar.toggle("Show comparison", True, key="poles_comparison")
    if constraint == "Same natural frequency":
        other_zeta = st.sidebar.slider("Comparison ζ", 0., 2., 0.8, 0.05, key="poles_other_zeta")
        other_omega = omega
    elif constraint == "Same damping ratio":
        other_omega = st.sidebar.slider("Comparison ωₙ (rad s⁻¹)", 0.5, 5., 3., 0.1, key="poles_other_omega")
        other_zeta = zeta
    else:
        minimum = max(0.5, zeta*omega + 0.05)
        other_omega = st.sidebar.slider("Comparison ωₙ (rad s⁻¹)", minimum, 5., max(3., minimum), 0.05, key="poles_other_real_omega")
        other_zeta = zeta * omega / other_omega
        st.sidebar.caption(f"Comparison ζ = {other_zeta:.3g}, keeping ζωₙ = {zeta*omega:.3g} s⁻¹.")
    kind = st.sidebar.radio("Input", ["Step", "Impulse"], horizontal=True, key="poles_input")
    horizon = st.sidebar.slider("Time window (s)", 2., 40., 12., key="poles_horizon")
    system = second_order(zeta, omega)
    systems = [(f"ζ={zeta:g}, ωₙ={omega:g}", system)]
    if comparison:
        systems.append((f"Comparison: ζ={other_zeta:.3g}, ωₙ={other_omega:g}", second_order(other_zeta, other_omega)))
    st.latex(r"G(s)=\frac{\omega_n^2}{s^2+2\zeta\omega_n s+\omega_n^2}")
    fig = plane(ct.poles(system))
    if comparison:
        p = ct.poles(systems[1][1])
        line(fig, p.real, p.imag, "Comparison poles", 1, mode="markers")
    if zeta <= 1:
        theta = np.linspace(np.pi/2, 3*np.pi/2, 150)
        line(fig, omega*np.cos(theta), omega*np.sin(theta), "Radius ωₙ", 3, "dot")
    left, right = st.columns(2)
    with left:
        chart(fig)
    with right:
        response = response_plot(systems, horizon, kind)
        if kind == "Step":
            response.add_hrect(y0=0.98, y1=1.02, fillcolor=COLORS[3], opacity=0.1, line_width=0)
        chart(response)
    st.write(stability_label(ct.poles(system)))
    if 0 < zeta < 1:
        overshoot = 100*np.exp(-np.pi*zeta/np.sqrt(1-zeta*zeta))
        st.write(f"Exact step overshoot: {overshoot:.1f}%. Peak time: "
                 f"{np.pi/(omega*np.sqrt(1-zeta*zeta)):.3g} s. "
                 f"2% settling-time approximation: 4/(ζωₙ) = {4/(zeta*omega):.3g} s.")
    elif zeta == 0:
        st.write("Undamped poles: sustained oscillation. A finite settling time is undefined.")
    else:
        st.write("Critical damping at ζ=1; overdamping for ζ>1. The underdamped peak-time formula does not apply.")
    st.write("ζ is the dimensionless damping ratio; ωₙ is the undamped natural frequency. For 0≤ζ<1, "
             "the poles are −ζωₙ ± jωₙ√(1−ζ²). The imaginary part sets oscillation frequency and "
             "the real part sets exponential decay. ζ=1 is critical damping; ζ>1 gives two real poles.")
    st.caption("Unity DC gain and no zeros. The shaded band is ±2% of the final step value. "
               "A curve may need a longer time window to settle.")

    recording_panel("poles", dict(family=family, zeta=zeta, omega=omega, comparison=comparison,
                    constraint=constraint, other_zeta=other_zeta, other_omega=other_omega, kind=kind, horizon=horizon))


@st.cache_data
def locus_data(index):
    example = LOCUS_EXAMPLES[index]
    gains = np.unique(np.r_[0., np.linspace(0, example.maximum_gain, 800),
                            np.geomspace(1e-5, example.maximum_gain, 500)])
    data = ct.root_locus_map(example.system(), gains=gains)
    return np.asarray(data.loci), gains


def root_activity():
    st.title("Construct and test a root locus")
    st.caption("Lecture 8 · Start points, real-axis segments, asymptotes and stability crossings")
    index = st.sidebar.selectbox("Lecture example", range(len(LOCUS_EXAMPLES)),
                                format_func=lambda i: LOCUS_EXAMPLES[i].label, key="root_index")
    example = LOCUS_EXAMPLES[index]
    gain = st.sidebar.slider("Gain K", 0., example.maximum_gain, example.initial_gain, 0.05, key=f"gain_{index}")
    show_rules = st.sidebar.toggle("Show construction guides", True, key="root_show_rules")
    horizon = st.sidebar.slider("Time window (s)", 2., 40., 12., key="root_horizon")
    prediction(example.question, example.explanation, "root_reveal")
    st.latex(rf"L(s)=K\,\bigl({example.formula}\bigr),\qquad D(s)+KN(s)=0")
    st.caption("G₀(s)=N(s)/D(s) is the fixed plant. Positive scalar K varies the loop L=KG₀; "
               "the characteristic equation D+KN=0 keeps all internal characteristic roots. "
               "The response is to a unit reference step from rest.")
    base = example.system()
    poles = characteristic_roots(base, gain)
    loci, gains = locus_data(index)
    fig = plane(ct.poles(base), "Root locus", ct.zeros(base))
    for branch in range(loci.shape[1]):
        fig.add_trace(go.Scatter(x=loci[:, branch].real, y=loci[:, branch].imag,
                                customdata=gains, mode="lines", name="Locus", showlegend=branch == 0,
                                line=dict(color=COLORS[0], width=2),
                                hovertemplate="K=%{customdata:.3g}<br>s=%{x:.3g}+j%{y:.3g}<extra></extra>"))
    line(fig, poles.real, poles.imag, f"Closed-loop poles: K={gain:g}", 1, mode="markers")
    if show_rules:
        real_points = sorted(float(p.real) for p in np.r_[ct.poles(base), ct.zeros(base)]
                             if abs(p.imag) < 1e-8)
        left_edge = min(float(loci.real.min()), real_points[0] if real_points else -1.) - 0.5
        right_edge = max(float(loci.real.max()), real_points[-1] if real_points else 1.) + 0.5
        edges = [left_edge] + real_points + [right_edge]
        for low, high in zip(edges[:-1], edges[1:]):
            if sum(p > (low+high)/2 for p in real_points) % 2:
                fig.add_shape(type="line", x0=low, x1=high, y0=0, y1=0,
                              line=dict(color=COLORS[3], width=6), layer="below")
        st.caption("Green segments satisfy the odd-number rule on the real axis. Dotted lines show asymptotes.")
        n = len(ct.poles(base)) - len(ct.zeros(base))
        if n > 0:
            centroid = float(np.real((sum(ct.poles(base))-sum(ct.zeros(base)))/n))
            radius = max(2., float(np.max(abs(loci))))
            for k in range(n):
                angle = (2*k+1)*np.pi/n
                fig.add_shape(type="line", x0=centroid, y0=0,
                              x1=centroid+radius*np.cos(angle), y1=radius*np.sin(angle),
                              line=dict(color="#9ca3af", dash="dot"))
            st.caption(f"Asymptote centroid: {centroid:g}. Angles: "
                       + ", ".join(f"{(2*k+1)*180/n:g}°" for k in range(n)))
    left, right = st.columns(2)
    with left:
        chart(fig)
    with right:
        chart(response_plot([("Closed-loop output", ct.feedback(gain*base))], horizon))
    st.write(f"**{stability_label(poles)}** · Characteristic roots: "
             + ", ".join(f"{p.real:.3g}{p.imag:+.3g}j" for p in poles))
    st.caption("Crosses mark open-loop poles; circles mark zeros; red markers show the selected characteristic roots. "
               "Unity negative feedback. At K=0 the input–output transfer is zero; the characteristic roots "
               "shown still mark the start of the locus. The locus is drawn over the finite gain range in the control.")
    recording_panel("root", dict(index=index, gain=gain, show_rules=show_rules, horizon=horizon))
    with st.expander("Test a candidate pole: angle first, then magnitude"):
        real = st.number_input("Candidate real part", value=-1., step=0.1)
        imag = st.number_input("Candidate imaginary part", value=1., step=0.1)
        point = complex(real, imag)
        if min(abs(point-ct.poles(base))) < 1e-9 or any(abs(point-ct.zeros(base)) < 1e-9):
            st.write("Choose a point away from an open-loop pole or zero to apply the finite-gain tests.")
        else:
            value = ct.evalfr(base, point)
            angle = np.angle(value, deg=True)
            error = abs((angle % 360)-180)
            st.write(f"Angle = {angle:.2f}°; distance from an odd multiple of 180° = {error:.2f}°.")
            if error < 0.1:
                st.write(f"Angle condition satisfied within 0.1°. Required K = {1/abs(value):.4g}.")
            else:
                st.write("The angle condition fails for positive K. Changing gain cannot place a pole here.")


def bode_activity():
    st.title("Build a Bode plot from its factors")
    st.caption("Lecture 14 · Corners, slopes, phase and the sinusoidal meaning of one frequency")
    prediction("What changes when a left-half-plane zero is reflected into the right half-plane?",
               "Its magnitude is unchanged, but its phase contribution changes sign. "
               "Magnitude alone cannot distinguish these two zeros.", "bode_reveal")
    gain = st.sidebar.slider("Gain K", 0.1, 100., 10., 0.1, key="bode_gain")
    a = st.sidebar.slider("Pole corner a (rad s⁻¹)", 0.1, 100., 1., 0.1, key="bode_a")
    add_zero = st.sidebar.toggle("Add a zero", False, key="bode_add_zero")
    b = st.sidebar.slider("Zero corner b (rad s⁻¹)", 0.1, 100., 5., 0.1, key="bode_b")
    rhp = st.sidebar.toggle("Right-half-plane zero", False, disabled=not add_zero, key="bode_rhp")
    integrator = st.sidebar.toggle("Add an integrator", False, key="bode_integrator")
    components = [("Gain K", ct.tf([gain], [1])), ("Real pole", ct.tf([a], [1, a]))]
    if add_zero:
        components.append(("Real zero", ct.tf([-1/b if rhp else 1/b, 1], [1])))
    if integrator:
        components.append(("Integrator", ct.tf([1], [1, 0])))
    system = ct.tf([1], [1])
    for _, factor in components:
        system *= factor
    zero_formula = (rf"(1{'-' if rhp else '+'}s/{b:g})" if add_zero else "")
    st.latex(rf"G(s)=\frac{{{gain:g}{zero_formula}}}{{(1+s/{a:g})" + ("s" if integrator else "") + "}")
    omega = np.geomspace(0.001, 1000, 1000)
    fig = bode(components + [("Sum of contributions", system)], omega)
    asymptote = 20*np.log10(gain) - 20*np.maximum(0, np.log10(omega/a))
    if add_zero:
        asymptote += 20*np.maximum(0, np.log10(omega/b))
    if integrator:
        asymptote -= 20*np.log10(omega)
    show_asymptote = st.sidebar.toggle("Show magnitude asymptote", True, key="bode_asymptote")
    if show_asymptote:
        fig.add_trace(go.Scatter(x=omega, y=asymptote, name="Magnitude asymptote",
                                line=dict(color="#374151", dash="dash")), row=1, col=1)
    show_phase = st.sidebar.toggle("Show phase approximation", False, key="bode_phase")
    if show_phase:
        phase_approx = -45*np.clip(1+np.log10(omega/a), 0, 2)
        if add_zero:
            phase_approx += (-1 if rhp else 1)*45*np.clip(1+np.log10(omega/b), 0, 2)
        if integrator:
            phase_approx -= 90
        fig.add_trace(go.Scatter(x=omega, y=phase_approx, name="Phase approximation",
                                line=dict(color="#374151", dash="dash")), row=2, col=1)
    for corner in ([a, b] if add_zero else [a]):
        fig.add_vline(x=corner, line_dash="dot", row=1, col=1)
    chart(fig)
    selected = 10**st.slider("Probe frequency log₁₀(ω)", -3., 3., 0., 0.05, key="bode_selected")
    value = ct.evalfr(system, 1j*selected)
    st.write(f"At ω={selected:.3g} rad s⁻¹: amplitude ratio = {abs(value):.3g}, "
             f"magnitude = {20*np.log10(abs(value)):.2f} dB, phase = {np.angle(value, deg=True):.2f}° (principal angle).")
    time = np.linspace(0, 4*2*np.pi/selected, 800)
    fig = go.Figure()
    line(fig, time, np.sin(selected*time), "Input sin(ωt)")
    line(fig, time, abs(value)*np.sin(selected*time + np.angle(value)), "Sinusoidal particular output", 1)
    chart(finish(fig, "One frequency in the time domain", "Time (s)", "Amplitude", 330))
    st.caption("The time plot shows the sinusoidal particular solution. With an integrator, the zero-initial-condition "
               "output can retain a constant offset. For a stable system, transients decay towards the sinusoidal response.")

    st.caption("a and b are positive corner frequencies, not signed pole/zero locations: the pole is −a; "
               "the zero is −b (left half-plane) or +b (right half-plane). Each non-integrating factor "
               "is normalised to unity at DC, so K is the DC gain when no integrator is present. "
               "Changing a from 1 therefore keeps the DC gain fixed rather than keeping the numerator of K/(s+a) fixed.")
    recording_panel("bode", dict(gain=gain, a=a, add_zero=add_zero, b=b, rhp=rhp, integrator=integrator,
                    show_asymptote=show_asymptote, show_phase=show_phase, selected=selected))


def compensation_activity():
    st.title("Design at crossover, then check the complete loop")
    st.caption("Lectures 9, 14–16 · PI, lead and lag compensation · Unity negative feedback")
    prediction("If a compensator adds phase, can we assume crossover stays fixed?",
               "The compensator changes magnitude as well as phase. Reset the gain at the intended crossover, "
               "then check the actual closed-loop poles and step response.", "comp_reveal")
    plant_name = st.sidebar.selectbox("Plant P(s)", ["1/(s+1) · PI example", "1/[s(s+1)(s+2)] · stability example"], key="comp_plant")
    plant = ct.tf([1], [1, 1]) if plant_name.startswith("1/(s+") else ct.tf([1], [1, 3, 2, 0])
    kind = st.sidebar.selectbox("Controller", ["PI", "Lead", "Lag", "Proportional"], key="comp_kind")
    zero, pole = 0.2, 0.02
    phi, centre, ratio = 30., 4., 10.
    if kind == "PI":
        zero = st.sidebar.number_input("PI zero ωᵢ (rad s⁻¹)", 0.01, 20., 0.2, 0.01, key="comp_pi_zero")
        st.latex(r"C(s)=K_p(1+\omega_i/s),\qquad K_i=K_p\omega_i")
    elif kind == "Lead":
        phi = st.sidebar.slider("Maximum lead (°)", 5., 70., 30., key="comp_phi")
        centre = st.sidebar.slider("Frequency of maximum lead (rad s⁻¹)", 0.1, 30., 4., 0.1, key="comp_centre")
        alpha = (1-np.sin(np.deg2rad(phi)))/(1+np.sin(np.deg2rad(phi)))
        zero, pole = centre*np.sqrt(alpha), centre/np.sqrt(alpha)
        st.latex(r"C(s)=K\frac{1+s/z}{1+s/p},\quad z<p")
        st.write(f"Zero: −{zero:.4g}; pole: −{pole:.4g}; magnitude at maximum lead: {1/np.sqrt(alpha):.4g}.")
    elif kind == "Lag":
        zero = st.sidebar.number_input("Lag zero z (rad s⁻¹)", 0.01, 20., 0.2, 0.01, key="comp_lag_zero")
        ratio = st.sidebar.slider("DC gain boost z/p", 1.1, 30., 10., 0.1, key="comp_ratio")
        pole = zero/ratio
        st.latex(r"C(s)=K\frac{s+z}{s+p},\quad p<z")
        st.write(f"Zero: −{zero:.4g}; pole: −{pole:.4g}; DC gain boost: {ratio:g}.")
    else:
        st.latex(r"C(s)=K")
    shape = controller(kind, zero, pole)
    target = st.sidebar.number_input("Intended crossover (rad s⁻¹)", 0.05, 30., 2., 0.05, key="comp_target")
    auto_gain = st.sidebar.toggle("Set gain for intended crossover", True, key="comp_auto_gain")
    gain = crossover_gain(plant, shape, target) if auto_gain else st.sidebar.number_input("Gain K", 0.01, 500., 2., 0.01, key="comp_gain")
    loop = gain*shape*plant
    baseline = gain*plant
    closed = ct.feedback(loop)
    roots = characteristic_roots(shape*plant, gain)
    status = stability_label(roots)
    st.write(f"**{status}** · Gain = {gain:.5g}" + (f"; Kᵢ = {gain*zero:.5g}" if kind == "PI" else ""))
    omega = np.geomspace(1e-4, 1e4, 2000)
    fig = bode([("Plant P", plant), ("Controller C", gain*shape), ("Loop CP", loop),
                ("Same gain, no compensation", baseline)], omega)
    gm, pm, _, wpc, wgc, _ = ct.stability_margins(loop, returnall=True)
    for frequency, margin in zip(wgc, pm):
        fig.add_vline(x=float(frequency), line_dash="dash", row=1, col=1)
        fig.add_shape(type="line", x0=float(frequency), x1=float(frequency),
                      y0=-180, y1=float(-180+margin), line=dict(color=COLORS[1], width=4), row=2, col=1)
    for frequency, margin in zip(wpc, gm):
        fig.add_shape(type="line", x0=float(frequency), x1=float(frequency), y0=0,
                      y1=float(-20*np.log10(margin)), line=dict(color=COLORS[2], width=4), row=1, col=1)
    chart(fig)
    if len(wgc):
        st.dataframe([{"Gain crossover (rad s⁻¹)": float(w), "Phase margin (°)": float(p)}
                      for w, p in zip(wgc, pm)], hide_index=True)
    else:
        st.write("No finite positive-frequency gain crossover; phase margin is undefined.")
    if len(wpc):
        st.dataframe([{"Phase crossover (rad s⁻¹)": float(w), "Gain margin (dB)": float(20*np.log10(g))}
                      for w, g in zip(wpc, gm)], hide_index=True)
    else:
        st.write("No finite −180° phase crossover; gain margin is infinite for these examples.")
    st.caption("Every finite crossover is listed. Stability is checked separately from the full characteristic "
               "polynomial; a single positive margin does not establish stability for every loop.")
    horizon = st.sidebar.slider("Time window (s)", 2., 80., 30., key="comp_horizon")
    left, right = st.columns(2)
    with left:
        chart(plane(roots, "Closed-loop characteristic roots"))
    with right:
        chart(response_plot([("Compensated", closed), ("Same gain, no compensation", ct.feedback(baseline))], horizon))
    if status == "Asymptotically stable":
        error = float(np.real(1-ct.dcgain(closed)))
        st.write(f"Unit-step steady-state error: {error:.4g}.")
    else:
        st.write("The final-value theorem cannot be used here to claim a finite steady-state step error.")
    st.caption("The comparison retains the same scalar gain. Lead uses unity DC gain before K; "
               "lag uses unity high-frequency gain before K, matching the lecture conventions.")

    st.latex(r"L=CP,\qquad T=\frac{L}{1+L},\qquad S=\frac{1}{1+L}")
    st.caption("The target crossover is a design choice, not a stability guarantee. Automatic gain resets K "
               "to make |L(jωc)|=1 at that frequency; disabling it lets you see crossover move. "
               "All positive corner values denote locations at negative real s. The step is a unit reference from rest.")
    recording_panel("compensation", dict(plant_name=plant_name, kind=kind, zero=zero, pole=pole, phi=phi, centre=centre,
                    ratio=ratio, target=target, auto_gain=auto_gain, gain=gain, horizon=horizon))


def sampling_activity():
    st.title("Sampling: what the graph between samples hides")
    st.caption("Lectures 10–13 · Pole mapping, numerical stability, aliasing and hold phase")
    mode = st.sidebar.radio("Experiment", ["Aliasing and hold", "Map a continuous pole"], key="sampling_mode")
    if mode == "Map a continuous pole":
        prediction("Can a stable continuous pole become unstable after a forward-Euler step?",
                   "Forward Euler maps s to 1+sT. For a real stable pole −a, stability requires 0<aT<2. "
                   "The exact map exp(sT) stays inside the unit circle for every T>0.", "map_reveal")
        a = st.sidebar.slider("Decay rate a (s⁻¹)", 0.1, 5., 1., 0.1, key="sampling_a")
        interval = st.sidebar.slider("Sampling interval T (s)", 0.05, 3., 0.5, 0.05, key="sampling_interval")
        methods = ["Exact", "Forward Euler", "Backward Euler", "Trapezoidal"]
        poles = np.array([discrete_pole(-a, interval, m) for m in methods])
        fig = plane([], "z-plane", unit_circle=True)
        for i, (method, p) in enumerate(zip(methods, poles)):
            line(fig, [p], [0], f"{method}: z={p:.3g}", i, mode="markers")
        modes = sampled_mode_plot(poles, interval, methods)
        left, right = st.columns(2)
        with left:
            chart(fig)
        with right:
            chart(modes)
        st.latex(r"z_{\rm exact}=e^{sT},\quad z_{\rm FE}=1+sT,\quad "
                 r"z_{\rm BE}=\frac1{1-sT},\quad z_{\rm trap}=\frac{1+sT/2}{1-sT/2}")
        st.write(f"Forward Euler |z| = {abs(poles[1]):.3g}. "
                 + ("Asymptotically stable." if abs(poles[1]) < 1 else
                    "On the unit circle: no decay." if np.isclose(abs(poles[1]), 1) else "Unstable: numerical growth."))
        st.caption("This is the free response xₖ=zᵏx₀ with x₀=1 and zero input. Start with a=1 and "
                   "move T through 0.5, 2 and 3 s: Forward Euler crosses z=−1 at aT=2. "
                   "For growing modes, the displayed sample sequence is shortened before large values "
                   "obscure the other methods. All plotted amplitudes are the actual values; none are clipped.")
        recording_panel("sampling", dict(mode=mode, a=a, interval=interval))
        return
    prediction("At 100 samples/s, can the samples distinguish a 70 Hz cosine from a 30 Hz cosine?",
               "Both cosines give exactly the same samples. The continuous curves differ between sample instants. "
               "An analogue anti-alias filter is needed before sampling.", "sample_reveal")
    frequency = st.sidebar.slider("Cosine frequency f (Hz)", 0., 200., 70., 1., key="sampling_frequency")
    sample_rate = st.sidebar.slider("Sampling frequency fₛ (Hz)", 10., 250., 100., 5., key="sampling_rate")
    duration = st.sidebar.slider("Time window (s)", 0.02, 0.5, 0.1, 0.01, key="sampling_duration")
    alias = alias_frequency(frequency, sample_rate)
    time = np.linspace(0, duration, 4000)
    samples = np.arange(int(duration*sample_rate)+1)/sample_rate
    fig = go.Figure()
    line(fig, time, np.cos(2*np.pi*frequency*time), f"Original: {frequency:g} Hz")
    line(fig, time, np.cos(2*np.pi*alias*time), f"Alias: {alias:g} Hz", 1, "dash")
    line(fig, samples, np.cos(2*np.pi*frequency*samples), "Shared samples", 2, mode="markers")
    show_hold = st.sidebar.toggle("Show zero-order hold", False, key="sampling_hold")
    if show_hold:
        fig.add_trace(go.Scatter(x=samples, y=np.cos(2*np.pi*frequency*samples), name="Held samples",
                                line=dict(shape="hv", color=COLORS[3])))
    chart(finish(fig, "Continuous signals and their shared samples", "Time (s)", "Amplitude"))
    st.write(f"Nyquist frequency = {sample_rate/2:g} Hz. Apparent cosine frequency = {alias:g} Hz.")
    if frequency >= sample_rate/2:
        st.warning("The strict sampling condition fₛ > 2f is not met. Equality is insufficient for general reconstruction.")
    crossover = st.slider("Loop crossover ωc (rad s⁻¹)", 1., 100., 20., 1., key="sampling_crossover")
    phase_loss = np.rad2deg(crossover/(2*sample_rate))
    hold = np.sinc(crossover/(2*np.pi*sample_rate))
    st.write(f"At this crossover the normalised hold magnitude is {abs(hold):.4f}; "
             f"the half-sample-delay phase contribution is −{phase_loss:.2f}°.")
    st.latex(r"H_{\rm hold}(j\omega)=e^{-j\omega T/2}\frac{\sin(\omega T/2)}{\omega T/2}")
    st.caption("The phase expression applies below the first hold zero; above it the sinc factor changes sign. "
               "A separate one-sample computational delay adds −ωT radians. "
               "The hold trace represents held signal samples; it is not ideal reconstruction.")

    st.latex(r"x(t)=\cos(2\pi ft),\quad t_k=k/f_s,\quad f_{\rm alias}=|((f+f_s/2)\bmod f_s)-f_s/2|")
    st.caption("f and fₛ are ordinary frequencies in Hz; ωc is angular frequency in rad/s. "
               "Sampling interval T=1/fₛ. The alias formula here is for a cosine; phase and sign need separate treatment for general signals.")
    recording_panel("sampling", dict(mode=mode, frequency=frequency, sample_rate=sample_rate, duration=duration,
                    show_hold=show_hold, crossover=crossover))
