"""Pure, numerically recomputed figures for lecture-activity parameter sweeps.

Every frame is evaluated from the model, rather than interpolating plotted curves.
The snapshot parameter names intentionally match the live activity controls.
"""

from functools import lru_cache

import control as ct
import numpy as np
import plotly.graph_objects as go

from .lecture_plots import COLORS, bode, finish, line, plane, response_plot, sampled_mode_plot
from .teaching import (
    LOCUS_EXAMPLES, alias_frequency, characteristic_roots, controller,
    crossover_gain, discrete_pole, second_order, stability_label,
)


def _title(fig, title):
    fig.update_layout(title_text=title, margin_t=70)
    return fig


def _poles(p):
    family = p.get("family", "Second order")
    horizon = p.get("horizon", 12.)
    if family == "First order":
        a = p.get("a", 1.)
        system = ct.tf([1], [1, a])
        caption = f"G(s)=1/(s+a), a={a:.3g} s⁻¹; pole={-a:.3g} s⁻¹"
        return [plane(ct.poles(system), caption),
                _title(response_plot([("Output", system)], horizon),
                       f"Unit-step response · {caption}")]
    zeta, omega = p.get("zeta", .4), p.get("omega", 2.)
    constraint = p.get("constraint", "Same natural frequency")
    if constraint == "Same natural frequency":
        other_zeta, other_omega = p.get("other_zeta", .8), omega
    elif constraint == "Same damping ratio":
        other_zeta, other_omega = zeta, p.get("other_omega", 3.)
    else:
        other_omega = p.get("other_omega", 3.)
        if p.get("comparison", True) and other_omega <= zeta*omega:
            raise ValueError("The same-real-part sweep leaves the underdamped comparison range. "
                             "Choose a higher comparison frequency or sweep one parameter at a time.")
        other_zeta = zeta*omega/other_omega
    system = second_order(zeta, omega)
    systems = [(f"ζ={zeta:.3g}, ωₙ={omega:.3g}", system)]
    fig = plane(ct.poles(system))
    if p.get("comparison", True):
        other = second_order(other_zeta, other_omega)
        systems.append((f"Comparison: ζ={other_zeta:.3g}, ωₙ={other_omega:.3g}", other))
        points = ct.poles(other)
        line(fig, points.real, points.imag, "Comparison poles", 1, mode="markers")
    if zeta <= 1:
        theta = np.linspace(np.pi/2, 3*np.pi/2, 150)
        line(fig, omega*np.cos(theta), omega*np.sin(theta), "Radius ωₙ", 3, "dot")
    caption = f"ζ={zeta:.3g}, ωₙ={omega:.3g} rad s⁻¹"
    kind = p.get("kind", "Step")
    response = response_plot(systems, horizon, kind)
    if kind == "Step":
        response.add_hrect(y0=.98, y1=1.02, fillcolor=COLORS[3], opacity=.1, line_width=0)
    return [_title(fig, f"Poles · {caption}"),
            _title(response, f"{kind} response · {caption}")]


@lru_cache(maxsize=6)
def _locus(index):
    example = LOCUS_EXAMPLES[index]
    gains = np.unique(np.r_[0., np.linspace(0, example.maximum_gain, 800),
                            np.geomspace(1e-5, example.maximum_gain, 500)])
    return np.asarray(ct.root_locus_map(example.system(), gains=gains).loci), gains


def _root(p):
    index, gain = int(p.get("index", 0)), p.get("gain", 1.)
    example = LOCUS_EXAMPLES[index]
    base = example.system()
    points = characteristic_roots(base, gain)
    loci, gains = _locus(index)
    caption = f"{example.label} · K={gain:.3g} · {stability_label(points)}"
    fig = plane(ct.poles(base), "Root locus · " + caption, ct.zeros(base))
    for branch in range(loci.shape[1]):
        fig.add_trace(go.Scatter(x=loci[:, branch].real, y=loci[:, branch].imag,
                                customdata=gains, mode="lines", name="Locus",
                                showlegend=branch == 0,
                                line=dict(color=COLORS[0], width=2)))
    line(fig, points.real, points.imag, f"Characteristic roots: K={gain:.3g}", 1, mode="markers")
    if p.get("show_rules", True):
        real_points = sorted(float(v.real) for v in np.r_[ct.poles(base), ct.zeros(base)]
                             if abs(v.imag) < 1e-8)
        left = min(float(loci.real.min()), real_points[0] if real_points else -1.) - .5
        right = max(float(loci.real.max()), real_points[-1] if real_points else 1.) + .5
        edges = [left] + real_points + [right]
        for low, high in zip(edges[:-1], edges[1:]):
            if sum(v > (low+high)/2 for v in real_points) % 2:
                fig.add_shape(type="line", x0=low, x1=high, y0=0, y1=0,
                              line=dict(color=COLORS[3], width=6), layer="below")
        n = len(ct.poles(base))-len(ct.zeros(base))
        if n > 0:
            centroid = float(np.real((sum(ct.poles(base))-sum(ct.zeros(base)))/n))
            radius = max(2., float(np.max(abs(loci))))
            for k in range(n):
                angle = (2*k+1)*np.pi/n
                fig.add_shape(type="line", x0=centroid, y0=0,
                              x1=centroid+radius*np.cos(angle), y1=radius*np.sin(angle),
                              line=dict(color="#9ca3af", dash="dot"))
    response = response_plot([("Closed-loop output", ct.feedback(gain*base))], p.get("horizon", 12.))
    return [fig, _title(response, "Unit-step response · " + caption)]


def _bode(p):
    gain, a, b = p.get("gain", 10.), p.get("a", 1.), p.get("b", 5.)
    add_zero, rhp = p.get("add_zero", False), p.get("rhp", False)
    integrator = p.get("integrator", False)
    components = [("Gain K", ct.tf([gain], [1])), ("Real pole", ct.tf([a], [1, a]))]
    if add_zero:
        components.append(("Real zero", ct.tf([-1/b if rhp else 1/b, 1], [1])))
    if integrator:
        components.append(("Integrator", ct.tf([1], [1, 0])))
    system = ct.tf([1], [1])
    for _, factor in components:
        system *= factor
    omega = np.geomspace(.001, 1000., 1000)
    fig = bode(components + [("Sum of contributions", system)], omega)
    if p.get("show_asymptote", True):
        asymptote = 20*np.log10(gain)-20*np.maximum(0, np.log10(omega/a))
        if add_zero:
            asymptote += 20*np.maximum(0, np.log10(omega/b))
        if integrator:
            asymptote -= 20*np.log10(omega)
        fig.add_trace(go.Scatter(x=omega, y=asymptote, name="Magnitude asymptote",
                                line=dict(color="#374151", dash="dash")), row=1, col=1)
    if p.get("show_phase", False):
        phase = -45*np.clip(1+np.log10(omega/a), 0, 2)
        if add_zero:
            phase += (-1 if rhp else 1)*45*np.clip(1+np.log10(omega/b), 0, 2)
        if integrator:
            phase -= 90
        fig.add_trace(go.Scatter(x=omega, y=phase, name="Phase approximation",
                                line=dict(color="#374151", dash="dash")), row=2, col=1)
    for corner in ([a, b] if add_zero else [a]):
        fig.add_vline(x=corner, line_dash="dot", row=1, col=1)
    caption = f"K={gain:.3g}, a={a:.3g} rad s⁻¹"
    if add_zero:
        caption += f", b={b:.3g} rad s⁻¹ ({'RHP' if rhp else 'LHP'} zero)"
    selected = p.get("selected", 1.)
    value = ct.evalfr(system, 1j*selected)
    time = np.linspace(0, 8*np.pi/selected, 800)
    probe = go.Figure()
    line(probe, time, np.sin(selected*time), "Input sin(ωt)")
    line(probe, time, abs(value)*np.sin(selected*time+np.angle(value)), "Sinusoidal particular output", 1)
    finish(probe, f"ω={selected:.3g} rad s⁻¹; |G|={abs(value):.3g}, phase={np.angle(value, deg=True):.2f}°",
           "Time (s)", "Amplitude", 330)
    return [_title(fig, "Bode factors · " + caption), probe]


def _compensation(p):
    plant_name = p.get("plant_name", "1/(s+1) · PI example")
    plant = ct.tf([1], [1, 1]) if plant_name.startswith("1/(s+") else ct.tf([1], [1, 3, 2, 0])
    kind, zero, pole = p.get("kind", "PI"), p.get("zero", .2), p.get("pole", .02)
    if kind == "Lead":
        alpha = (1-np.sin(np.deg2rad(p.get("phi", 30.))))/(1+np.sin(np.deg2rad(p.get("phi", 30.))))
        zero, pole = p.get("centre", 4.)*np.sqrt(alpha), p.get("centre", 4.)/np.sqrt(alpha)
    elif kind == "Lag":
        pole = zero/p.get("ratio", 10.)
    shape = controller(kind, zero, pole)
    target = p.get("target", 2.)
    auto_gain = p.get("auto_gain", True)
    gain = crossover_gain(plant, shape, target) if auto_gain else p.get("gain", 2.)
    loop, baseline = gain*shape*plant, gain*plant
    roots = characteristic_roots(shape*plant, gain)
    caption = f"{kind} · K={gain:.4g}"
    caption += f", target ωc={target:.3g} rad s⁻¹" if auto_gain else " (manual gain)"
    if kind in ("PI", "Lead", "Lag"):
        caption += f", z={zero:.3g}"
    if kind in ("Lead", "Lag"):
        caption += f", p={pole:.3g}"
    fig = bode([("Plant P", plant), ("Controller C", gain*shape), ("Loop CP", loop),
                ("Same gain, no compensation", baseline)], np.geomspace(1e-4, 1e4, 2000))
    gm, pm, _, wpc, wgc, _ = ct.stability_margins(loop, returnall=True)
    for frequency, margin in zip(wgc, pm):
        if np.isfinite(frequency) and np.isfinite(margin):
            fig.add_vline(x=float(frequency), line_dash="dash", row=1, col=1)
            fig.add_shape(type="line", x0=float(frequency), x1=float(frequency), y0=-180,
                          y1=float(-180+margin), line=dict(color=COLORS[1], width=4), row=2, col=1)
    for frequency, margin in zip(wpc, gm):
        if np.isfinite(frequency) and np.isfinite(margin) and margin > 0:
            fig.add_shape(type="line", x0=float(frequency), x1=float(frequency), y0=0,
                          y1=float(-20*np.log10(margin)), line=dict(color=COLORS[2], width=4), row=1, col=1)
    response = response_plot([("Compensated", ct.feedback(loop)),
                              ("Same gain, no compensation", ct.feedback(baseline))], p.get("horizon", 30.))
    return [_title(fig, caption),
            plane(roots, "Characteristic roots · " + stability_label(roots)),
            _title(response, "Unit-step response · " + caption)]


def _sampling(p):
    if p.get("mode", "Aliasing and hold") == "Map a continuous pole":
        a, interval = p.get("a", 1.), p.get("interval", .5)
        methods = ["Exact", "Forward Euler", "Backward Euler", "Trapezoidal"]
        poles = [discrete_pole(-a, interval, method) for method in methods]
        caption = f"s=−{a:.3g} s⁻¹, T={interval:.3g} s, aT={a*interval:.3g}"
        fig = plane([], "z-plane · " + caption, unit_circle=True)
        for i, (method, pole) in enumerate(zip(methods, poles)):
            line(fig, [pole], [0], f"{method}: z={pole:.3g}", i, mode="markers")
        response = sampled_mode_plot(poles, interval, methods)
        return [fig, _title(response, "Free response, x₀=1 · " + caption)]
    frequency, sample_rate = p.get("frequency", 70.), p.get("sample_rate", 100.)
    duration, crossover = p.get("duration", .1), p.get("crossover", 20.)
    alias = alias_frequency(frequency, sample_rate)
    time = np.linspace(0, duration, 4000)
    samples = np.arange(int(duration*sample_rate)+1)/sample_rate
    fig = go.Figure()
    line(fig, time, np.cos(2*np.pi*frequency*time), f"Original: {frequency:.3g} Hz")
    line(fig, time, np.cos(2*np.pi*alias*time), f"Alias: {alias:.3g} Hz", 1, "dash")
    line(fig, samples, np.cos(2*np.pi*frequency*samples), "Shared samples", 2, mode="markers")
    if p.get("show_hold", False):
        fig.add_trace(go.Scatter(x=samples, y=np.cos(2*np.pi*frequency*samples), name="Held samples",
                                line=dict(shape="hv", color=COLORS[3])))
    title = f"f={frequency:.3g} Hz, fₛ={sample_rate:.3g} Hz, alias={alias:.3g} Hz"
    finish(fig, title, "Time (s)", "Amplitude")
    fig.add_annotation(text=f"At ωc={crossover:.3g} rad s⁻¹: hold delay phase = −{np.rad2deg(crossover/(2*sample_rate)):.2f}°",
                       x=.5, y=1.03, xref="paper", yref="paper", showarrow=False)
    return [fig]


def scene_figures(activity_id, params):
    """Evaluate the physical model at one snapshot of an activity's controls.

    Only numerical controls should interpolate. Model/experiment/controller names,
    root-locus example index and option toggles must agree at both endpoints.
    """
    renderers = {"poles": _poles, "root": _root, "bode": _bode,
                 "compensation": _compensation, "sampling": _sampling}
    try:
        renderer = renderers[activity_id]
    except KeyError:
        raise ValueError(f"Unknown recording activity: {activity_id}") from None
    return renderer(params)
