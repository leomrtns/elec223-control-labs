#!/usr/bin/env python3
"""Generate the tutorial's actual numerical examples without a browser.

From the checkout, run ``.venv/bin/python scripts/generate_docs_assets.py``.
Use ``--only pid state-space`` to rebuild selected activities, or
``--stills-only`` for a quick static-image check. Paths resolve relative to this
script, so the command also works from another working directory.

The PNGs show the representative lecture settings below. The GIFs recompute
the same physical models at five frames per second, using the same renderer as
the app's recording mode. Playback lasts eight seconds by default; the aliasing
comparison uses fifteen seconds with pauses at matching frequencies.
``docs/assets/manifest.json`` records the recipes,
viewports and timing so the examples can be audited and checked automatically.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import sys
from typing import Callable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.dont_write_bytecode = True
os.environ.setdefault("XDG_CACHE_HOME", str(PROJECT_ROOT / ".cache"))
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".cache" / "matplotlib"))
LOCAL_TEMP_ROOT = PROJECT_ROOT / ".cache" / "tmp"
LOCAL_TEMP_ROOT.mkdir(parents=True, exist_ok=True)
os.environ["TMPDIR"] = str(LOCAL_TEMP_ROOT)

from PIL import Image  # noqa: E402

from control_labs.pid import pid_scene  # noqa: E402
from control_labs.margin_design import gain_margin_scene, margin_design_scene, ramp_step_figure  # noqa: E402
from control_labs.recording import (  # noqa: E402
    TITLES, equation_caption, make_gif, parameter_caption, recording_title,
)
from control_labs.recording_raster import render_frame  # noqa: E402
from control_labs.recording_scenes import scene_figures  # noqa: E402
from control_labs.state_space import state_space_scene  # noqa: E402


GIF_SECONDS = 8.0
GIF_FPS = 5
ENDPOINT_HOLD_SECONDS = .8
DIMENSIONS = (1280, 720)


@dataclass(frozen=True)
class Example:
    activity: str
    initial: dict
    final: dict
    still: dict
    still_caption: str
    renderer: Callable
    axis_limits: dict
    still_axis_limits: dict
    axis_rationale: str
    duration_seconds: float = GIF_SECONDS
    pause_at: tuple = ()
    pause_seconds: float = ENDPOINT_HOLD_SECONDS


def _lead_lag_renderer(parameters):
    from control_labs.lead_lag import lead_lag_scene
    return lead_lag_scene(parameters)


def _analogue_digital_renderer(parameters):
    from control_labs.analogue_digital import analogue_digital_scene
    return analogue_digital_scene(parameters)


def _sampled_feedback_renderer(parameters):
    from control_labs.sampled_feedback import sampled_feedback_scene
    return sampled_feedback_scene(parameters)


def _observer_renderer(parameters):
    from control_labs.observer import observer_scene
    return observer_scene(parameters)


def _example(activity, initial, final_changes, still_changes, still_caption, *,
             axis_limits=None, still_axis_limits=None, axis_rationale="",
             duration_seconds=GIF_SECONDS, pause_at=(), pause_seconds=ENDPOINT_HOLD_SECONDS):
    """Keep one complete parameter schema at both GIF endpoints."""
    renderer = {"pid": pid_scene, "state_space": state_space_scene,
                "lead_lag": _lead_lag_renderer,
                "analogue_digital": _analogue_digital_renderer,
                "margin_design": margin_design_scene, "gain_margin": gain_margin_scene,
                "sampled_feedback": _sampled_feedback_renderer, "observer": _observer_renderer}.get(activity)
    if renderer is None:
        renderer = lambda values: scene_figures(activity, values)
    return Example(activity, initial, dict(initial, **final_changes),
                   dict(initial, **still_changes), still_caption, renderer,
                   axis_limits or {}, still_axis_limits if still_axis_limits is not None else axis_limits or {},
                   axis_rationale, duration_seconds, tuple(pause_at), pause_seconds)


def examples():
    """Lecture recipes; numerical values use the app's physical units."""
    recipes = {
        "lect14-gain-margins": _example(
            "gain_margin", dict(gain=3.), dict(gain=11.), dict(gain=5.),
            "Lecture 14 · K = 5 · The unscaled plant's unity-loop level is −13.98 dB",
            axis_rationale="The shared frequency axes retain both crossovers as K varies. "
                           "The dashed green curve is the unscaled plant and the green level is −20 log₁₀ K.",
            duration_seconds=10., pause_at=(.25, .875)),
        "lect16-lead": _example(
            "margin_design", dict(experiment="Lead at 2 rad/s", phi=0.),
            dict(phi=30.), dict(phi=30.),
            "Lecture 16 · Lead at 2 rad/s · Phase margin 60.96° · Gain margin 14.73 dB · Ramp error 0.594",
            axis_rationale="Fixed Bode axes show the lead phase lift and the lower low-frequency gain."),
        "lect16-lead-lag": _example(
            "margin_design", dict(experiment="Lead and lag at 2 rad/s", phi=30., ratio=1.),
            dict(ratio=2.), dict(ratio=2.),
            "Lecture 16 · 30° lead · Lag zero 0.08 rad/s · Gain boost 2 · Ramp error 0.297",
            axis_rationale="The Bode axes retain the two crossovers and the low-frequency gain recovery."),
        "sampled-feedback": _example(
            "sampled_feedback", dict(gain=2., interval=math.log(2)/2, delay=False), dict(gain=8.), dict(gain=8.),
            "T = ln(2)/2 s · K = 8 · Continuous feedback stays stable while the held loop has z = −1.5",
            axis_rationale="One range includes the unit circle, the path through z = −1 and all five hold intervals.",
            pause_at=(2/3,)),
        "observer": _example(
            "observer", dict(controller_rate=4., observer_rate=4., initial_position=1., initial_velocity=0., horizon=3.),
            dict(observer_rate=6.), dict(observer_rate=6.),
            "Lecture 18 · Controller poles −4, −5 · Observer poles −6, −7 · Only position is measured",
            axis_rationale="Shared axes retain the fixed controller poles and show the change in estimation error."),
        "poles": _example(
            "poles",
            dict(family="Second order", constraint="Same natural frequency", zeta=.1,
                 omega=2., comparison=False, kind="Step", horizon=12.),
            dict(zeta=1.2), dict(zeta=.4, comparison=True, other_zeta=.8),
            "Lectures 5–7 · ζ = 0.4 versus ζ = 0.8 at ωₙ = 2 rad/s · unit step · zero initial conditions",
            axis_limits={"0.x": [-4.2, .4], "0.y": [-2.3, 2.3], "1.x": [0., 12.], "1.y": [-.05, 1.8]},
            still_axis_limits={"0.x": [-2.5, .3], "0.y": [-2.3, 2.3], "1.x": [0., 12.], "1.y": [-.05, 1.4]},
            axis_rationale="The pole view includes the entire ζ=.1→1.2 trajectory at ωₙ=2. "
                           "The response range retains the ζ=.1 peak≈1.729. The common 12 s window "
                           "does not imply that this low-damping response has settled; its approximate "
                           "2% settling time is 20 s."),
        "root-locus": _example(
            "root",
            dict(index=3, gain=0., show_rules=True, horizon=4.),
            dict(gain=8.), dict(gain=6.),
            "Lecture 8 · K = 6 · characteristic roots −3, ±j√2 · stability boundary",
            axis_limits={"0.x": [-3.6, .6], "0.y": [-1.9, 1.9], "1.x": [0., 4.]},
            axis_rationale="The pole view contains all selected characteristic roots for K=0→8, "
                           "including the origin and the K=6 crossing. Distant asymptote guides and "
                           "the rest of the contextual K≤15 locus do not set the viewport. The 4 s response "
                           "window shows the emerging unstable oscillation without huge late growth."),
        "bode": _example(
            "bode",
            dict(gain=10., a=.2, add_zero=False, integrator=False,
                 show_asymptote=True, show_phase=False, selected=1.),
            dict(a=5.), dict(a=1.),
            "Lecture 14 · G(s) = 10/(1+s) · probe ω = 1 rad/s · corner magnitude −3 dB relative to DC",
            axis_limits={"0.x": [.01, 100.], "0.x2": [.01, 100.], "0.y": [-60., 25.],
                         "0.y2": [-100., 10.], "1.x": [0., 8*math.pi], "1.y": [-10.5, 10.5]},
            axis_rationale="The 0.01–100 rad/s band surrounds every moving corner a=.2→5. In this band "
                           "the pole contribution reaches −53.98 dB and total magnitude spans −33.98..20 dB; "
                           "phase stays within −89.89..0°. Fixed y limits exclude off-band data and "
                           "the irrelevant −180° construction guide. Every signal value inside the "
                           "visible frequency band remains in view. The probe shows four full periods."),
        "compensation": _example(
            "compensation",
            dict(plant_name="1/(s+1) · PI example", kind="Lead", phi=5., centre=4.,
                 target=2., auto_gain=True, horizon=3.),
            dict(phi=60.), dict(kind="PI", zero=.2, pole=.02, horizon=30.),
            "Lecture 15 · P(s) = 1/(s+1) · PI zero ωᵢ = 0.2 rad/s · target crossover 2 rad/s · Kp ≈ 2.225, Ki ≈ 0.445",
            axis_limits={"0.x": [.01, 100.], "0.x2": [.01, 100.], "0.y": [-45., 40.],
                         "0.y2": [-190., 70.], "2.x": [0., 3.], "2.y": [-.05, 1.05]},
            still_axis_limits={"0.x": [.01, 100.], "0.x2": [.01, 100.], "0.y": [-45., 40.],
                               "0.y2": [-190., 70.], "2.x": [0., 30.], "2.y": [-.05, 1.05]},
            axis_rationale="The 0.01–100 rad/s band includes the PI zero at .2, crossover at 2 and all "
                           "Lead breaks (about 1.07..14.93 rad/s). Y limits retain every visible factor, "
                           "the PI low-frequency boost and the −180° margin reference. The Lead sweep "
                           "and same-gain baseline have worst 2% settling≈1.894 s, so a 3 s response "
                           "window is sufficient. The separate PI still uses 30 s to show its slow tail."),
        "margin-design-lead-dc": _example(
            "margin_design",
            dict(experiment="Lead with fixed DC gain", phi=0., centre=math.sqrt(2)),
            dict(phi=40.), dict(phi=40.),
            "Lectures 14–16 · Maximum lead 40° at √2 rad/s · DC gain held at 3√3",
            axis_rationale="A fixed logarithmic frequency range retains the loop curves and both crossovers "
                           "as the gain crossover rises from approximately 1.41 to 2.24 rad/s and the "
                           "phase crossover rises from approximately 1.73 to 2.92 rad/s."),
        "margin-design-lead-crossover": _example(
            "margin_design",
            dict(experiment="Lead at fixed crossover", phi=0., centre=math.sqrt(2)),
            dict(phi=40.), dict(phi=40.),
            "Lectures 14–16 · Maximum lead 40° at √2 rad/s · Gain crossover held at √2 rad/s",
            axis_rationale="The same Bode axes retain the fall in low-frequency gain as the scalar gain "
                           "is reduced. The gain crossover remains at √2 rad/s and the phase crossover "
                           "moves within the plotted range."),
        "margin-design-lag": _example(
            "margin_design",
            dict(experiment="Lag at fixed crossover", ratio=1., zero=.15),
            dict(ratio=4.), dict(ratio=4.),
            "Lectures 14–16 · Lag zero corner 0.15 rad/s · z/p = 4 · Gain crossover held at √2 rad/s",
            axis_rationale="The same Bode axes show the low-frequency gain boost and the phase lag below "
                           "crossover. The phase crossover stays visible as it shifts from approximately "
                           "1.73 to 1.64 rad/s."),
        "sampling": _example(
            "sampling",
            dict(mode="Map a continuous pole", a=1., interval=.5),
            dict(interval=3.),
            dict(mode="Aliasing and hold", frequency=70., sample_rate=100., duration=.1,
                 show_hold=True, crossover=20.),
            "Lectures 10–13 · 70 Hz and 30 Hz cosines share their 100 Hz samples · zero-order hold shown",
            axis_limits={"0.x": [-2.3, 1.3], "0.y": [-1.3, 1.3], "1.x": [0., 15.]},
            still_axis_limits={"0.x": [0., .1], "0.y": [-1.1, 1.1]},
            axis_rationale="The z-plane retains the entire unit circle and the FE endpoint z=−2. "
                           "The common 0..15 s response view is explicitly labelled; later time samples are "
                           "outside the viewport. The app's independent bounded-growth sample cutoff and "
                           "its warning remain unchanged; amplitudes are never rescaled. All final T=3 s "
                           "displayed samples through 12 s remain visible. The PNG instead shows aliasing over 0.1 s."),
        "pid": _example(
            "pid",
            dict(kind="PD", mass=1., damping=10., stiffness=20., kp=300., ki=0., kd=0.,
                 horizon=1., comparison=False, overlays=["P"], measure_guides=True),
            dict(kd=10.), dict(kd=10.),
            "Lecture 1 · m = 1 kg, b = 10 N s/m, k = 20 N/m · PD: Kp = 300, Kd = 10 · P overlay: Kp = 300",
            axis_limits={"0.x": [0., 1.]},
            axis_rationale="PD with Kd=0→10 settles in about .772→.290 s, so 0..1 s displays the "
                           "transient and its tail. Fixed y bounds include all swept overshoots and the "
                           "unchanged P comparator. Derivative action does not remove the .0625 m final error."),
        "state-space": _example(
            "state_space",
            dict(model="Hidden mode", hidden_rate=-.8, input_coupling=0., output_coupling=0.,
                 force=0., x1_initial=1., x2_initial=1., horizon=4.),
            dict(hidden_rate=.8), dict(hidden_rate=2.),
            "Lectures 17–18 · A = diag(−1, 2), B₂ = C₂ = 0 · u = 0 · x(0) = [1, 1]ᵀ · y = x₁",
            axis_limits={"0.x": [-1.3, 1.1], "0.y": [-1.1, 1.1], "1.x": [0., 4.],
                         "1.x2": [0., 4.], "1.y": [0., 1.1], "1.y2": [0., 26.]},
            still_axis_limits={"0.x": [-1.3, 2.3], "0.y": [-1.4, 1.4], "1.x": [0., 4.],
                               "1.x2": [0., 4.], "1.y": [0., 1.1], "1.y2": [0., 3100.]},
            axis_rationale="The common 4 s window separates measured y=x₁=e^(−t) from hidden x₂=e^(λ₂t). "
                           "The GIF hidden-state maximum is exp(3.2)≈24.53; the separate lecture λ₂=2 PNG "
                           "reaches exp(8)≈2981 and needs its own 0..3100 scale. The measured output "
                           "remains visible on its own axis in both cases."),
        "lead-lag": _example(
            "lead_lag",
            dict(view="With P and PI/PID", family="Lead", mass=1., damping=10., stiffness=20., gain=300., phi=5.,
                 centre=10., comparator="PID", kp=350., ki=300., kd=50., filter_time=.02, horizon=1.),
            dict(phi=50.), dict(phi=50.),
            "Lectures 1, 15–16 · lead gain K = 300 · maximum lead 50° at 10 rad/s · "
            "P baseline K = 300 · filtered PID Kp = 350, Ki = 300, Kd = 50, Tf = 0.02 s",
            axis_limits={"0.x": [0., 1.], "1.x": [.01, 1000.], "1.x2": [.01, 1000.],
                         "1.y": [45., 95.], "1.y2": [-100., 100.]},
            axis_rationale="The common 0..1 s response window compares the lead compensator, "
                           "proportional baseline and filtered PID on the same physical plant and "
                           "unit reference. The 0.01..1000 rad/s controller view shows the low-frequency "
                           "integral contribution and the high-frequency lead/filtered-derivative gains. "
                           "All visible controller curves lie within 49.54..89.54 dB and −89.33..50.77° "
                           "throughout the sweep; fixed 45..95 dB and −100..100° ranges retain them. "
                           "The 0 dB and −180° contextual guides lie outside this controller comparison."),
        "lead-comparison": _example(
            "lead_lag",
            dict(view="With P and PI/PID", family="Lead", mass=1., damping=10., stiffness=20.,
                 gain=300., phi=5., centre=10., comparator="PID", kp=350., ki=300., kd=50.,
                 filter_time=.02, horizon=1.),
            dict(phi=50.), dict(phi=50.),
            "Lectures 15–16 · lead K = 300 · maximum lead 50° at 10 rad/s · P baseline K = 300 · "
            "filtered PID Kp = 350, Ki = 300, Kd = 50, Tf = 0.02 s",
            axis_limits={"0.x": [0., 1.], "1.x": [.01, 1000.], "1.x2": [.01, 1000.],
                         "1.y": [45., 95.], "1.y2": [-100., 100.]},
            axis_rationale="The 0..1 s response view compares the lead compensator, its P baseline "
                           "at the same scalar gain and the filtered PID. Lead DC gain stays 300 "
                           "while maximum lead grows from 5° to 50°. The fixed controller ranges "
                           "retain all three controllers, including the PID integral contribution."),
        "lag-comparison": _example(
            "lead_lag",
            dict(view="With P and PI/PID", family="Lag", mass=1., damping=10., stiffness=20.,
                 gain=30., zero=.2, ratio=2., comparator="PID", kp=350., ki=300., kd=50.,
                 filter_time=.02, horizon=30.),
            dict(ratio=20.), dict(ratio=20.),
            "Lecture 16 · lag K = 30 · zero z = 0.2 rad/s · DC boost z/p = 20 · P baseline K = 30 · "
            "filtered PID Kp = 350, Ki = 300, Kd = 50, Tf = 0.02 s",
            axis_limits={"0.x": [0., 30.], "1.x": [.001, 1000.], "1.x2": [.001, 1000.],
                         "1.y": [25., 115.], "1.y2": [-100., 100.]},
            axis_rationale="The 0..30 s response view retains the lag compensator's slow approach "
                           "to its theoretical final displacement alongside P at the same scalar gain "
                           "and filtered PID. Increasing z/p from 2 to 20 moves "
                           "the pole from −.1 to −.01 s⁻¹ and changes final displacement from .75 "
                           "to about .9677 m. The controller view includes the finite DC plateau, "
                           "the fixed zero and the high-frequency gain of 30. Its 0.001..1000 rad/s "
                           "band and 25..115 dB range also retain the PID low-frequency gain."),
        "aliasing": _example(
            "analogue_digital",
            dict(reference_frequency=70., candidate_frequency=20., sample_rate=100., amplitude=1.,
                 reference_phase=math.pi/2, candidate_phase=math.pi/2, duration=.1),
            dict(candidate_frequency=140.), dict(candidate_frequency=30.),
            "Lectures 10–13 · fixed reference 70 Hz · candidate 30 Hz · sampling 100 Hz · "
            "amplitude 1 V · both phases 90° · reference samples and zero-order hold",
            axis_limits={"0.x": [0., .1], "0.y": [-1.15, 1.15]},
            axis_rationale="A fixed 70 Hz reference, its samples and its held output stay visible while "
                           "the red candidate sweeps 20..140 Hz. Both phases are π/2, so candidates "
                           "at 30, 70 and 130 Hz have exactly the same infinite sample sequence. "
                           "The fifteen-second loop pauses at all three matches. The fixed 0..0.1 s "
                           "time interval and ±1.15 V range retain the complete visible signals.",
            duration_seconds=15., pause_at=(1/12, 5/12, 11/12)),
    }
    pid_cases = {
        "pid-p": ("P", 20., 0., 0., {"kp": 300.}, 1.,
                  "P: Kp=20→300 changes final displacement .5→.9375 m and increases overshoot; 1 s retains the transient."),
        "pid-i": ("I", 0., 10., 0., {"ki": 100.}, 8.,
                  "I: Ki=10→100 is shown over a 0..8 s response window. "
                  "Timing measures describe only that displayed interval."),
        "pid-d": ("D", 0., 0., 5., {"kd": 50.}, 10.,
                  "D: Kd=5→50 is shown over a 0..10 s response window. "
                  "A labelled initial 1 s inset shows the same trace's rapid rise. "
                  "Final error stays 1 m; normalized rise, settling and overshoot "
                  "are undefined for a zero final displacement."),
        "pid-pi": ("PI", 30., 10., 0., {"ki": 70.}, 12.,
                   "PI: fixed Kp=30, Ki=10→70 is shown over a 0..12 s response window. "
                   "A longer calculation can establish the remaining settling requirement."),
        "pid-id": ("ID", 0., 70., 0., {"kd": 30.}, 12.,
                   "ID: fixed Ki=70, Kd=0→30 is shown over a 0..12 s response window. "
                   "Timing measures remain unconfirmed when appropriate; final error is theoretical."),
        "pid-pid": ("PID", 350., 300., 0., {"kd": 50.}, 1.,
                    "PID: fixed Kp=350, Ki=300, Kd=0→50 is shown over a 0..1 s response window. "
                    "The close-up resolves the early transient; timing labels describe the displayed interval "
                    "and the theoretical DC error remains visible."),
    }
    for name, (kind, kp, ki, kd, changes, horizon, rationale) in pid_cases.items():
        initial = dict(kind=kind, mass=1., damping=10., stiffness=20., kp=kp, ki=ki, kd=kd,
                       horizon=horizon, comparison=False, overlays=[], measure_guides=True)
        final = dict(initial, **changes)
        caption = (f"Lecture 1 · {kind}: Kp = {final['kp']:g}, Ki = {final['ki']:g}, Kd = {final['kd']:g} · "
                   f"m = 1 kg, b = 10 N s/m, k = 20 N/m · response window {horizon:g} s")
        limits = {"0.x": [0., horizon]}
        if kind == "D":
            limits.update({"0.x2": [0., 1.], "0.y2": [0., .9]})
        recipes[name] = _example("pid", initial, changes, changes, caption,
                                 axis_limits=limits, axis_rationale=rationale)
    return recipes


def _figures(example, parameters, *, still=False):
    """Apply documented viewports without changing the numerical model."""
    figures = example.renderer(deepcopy(parameters))
    if example.activity == "pid" and parameters.get("kind") == "D":
        # The requested 10 s view shows the return toward zero, while
        # the early rise is sub-second. Repeat exactly the existing trace in
        # a labelled inset; no amplitudes, samples or model parameters change.
        pulse = deepcopy(figures[0].data[0])
        pulse.update(xaxis="x2", yaxis="y2", showlegend=False)
        figures[0].add_trace(pulse)
        figures[0].update_layout(
            xaxis2=dict(domain=[.50, .97], anchor="y2", title="Time (s)"),
            yaxis2=dict(domain=[.52, .91], anchor="x2", title="q (m)"))
        figures[0].add_annotation(x=.735, y=.94, xref="paper", yref="paper", showarrow=False,
                                  text="Initial 1 s (same data)", bgcolor="white")
    limits = example.still_axis_limits if still else example.axis_limits
    for key, values in limits.items():
        figure_index, reference = key.split(".")
        figure = figures[int(figure_index)]
        axis_name = reference[0] + "axis" + reference[1:]
        settings = getattr(figure.layout, axis_name)
        axis_range = [math.log10(value) for value in values] if settings.type == "log" else values
        figure.update_layout({axis_name: {"range": axis_range, "autorange": False}})
    if example.activity == "sampling" and parameters.get("mode") == "Map a continuous pole":
        figures[1].update_layout(title_text=figures[1].layout.title.text
                                 + "<br>0–15 s view; later samples outside view")
    return figures


def _verify_gif(path, example=None):
    """Check the saved artifact rather than assuming encoder settings survived."""
    with Image.open(path) as image:
        if image.size != DIMENSIONS or image.info.get("loop") != 0:
            raise RuntimeError(f"Incorrect GIF dimensions or loop setting: {path}")
        frame_count = image.n_frames
        durations = []
        for index in range(frame_count):
            image.seek(index)
            durations.append(image.info.get("duration", 0))
        duration_ms = sum(durations)
        seconds = example.duration_seconds if example is not None else GIF_SECONDS
        if not 2 <= frame_count <= round(seconds * GIF_FPS) or duration_ms != round(seconds * 1000):
            raise RuntimeError(f"Incorrect GIF frame count or duration: {path}")
        if min(durations[0], durations[-1]) < ENDPOINT_HOLD_SECONDS * 1000:
            raise RuntimeError(f"Missing endpoint pause: {path}")
        if example is not None and example.pause_at:
            held = sum(value >= round(example.pause_seconds * 1000) for value in durations)
            if held < 2 + len(example.pause_at):
                raise RuntimeError(f"Missing matching-frequency pause: {path}")
    return frame_count, duration_ms


def generate(example, name, destination, stills_only=False):
    destination.mkdir(parents=True, exist_ok=True)
    activity_title = TITLES[example.activity]
    if name in ("lead-comparison", "lag-comparison"):
        activity_title = f"{example.initial['family']} with P and filtered PID"
    if example.activity == "margin_design":
        activity_title = recording_title(example.activity, example.initial)
    title = activity_title + "\n" + equation_caption(example.activity, example.still)
    still_path = destination / f"{name}.png"
    render_frame(_figures(example, example.still, still=True), title=title,
                 caption=example.still_caption).save(still_path, optimize=True)
    print(f"{still_path.relative_to(destination)}: {still_path.stat().st_size / 1024:.0f} KiB", flush=True)
    if name == "lect16-lead-lag":
        render_frame([ramp_step_figure()], title="Lecture 16 · Compare the three designs at 2 rad/s",
                     caption="Gain only, lead and lead + lag · Unity negative feedback").save(
                         destination / "lect16-step-comparison.png", optimize=True)
    if stills_only:
        return

    gif_title = activity_title + "\n" + equation_caption(example.activity, example.initial)
    gif_path = destination / f"{name}.gif"
    gif_path.write_bytes(make_gif(deepcopy(example.initial), deepcopy(example.final), example.duration_seconds,
                                  lambda values: _figures(example, values), fps=GIF_FPS, title=gif_title,
                                  endpoint_hold=ENDPOINT_HOLD_SECONDS, pause_at=example.pause_at,
                                  pause_seconds=example.pause_seconds))
    frames, duration_ms = _verify_gif(gif_path, example)
    changed = [key for key in example.initial if example.initial[key] != example.final[key]]
    print(f"{gif_path.relative_to(destination)}: {gif_path.stat().st_size / 1024:.0f} KiB, "
          f"{frames} frames, {duration_ms / 1000:g} s, loop forever\n"
          f"  {parameter_caption(example.initial, changed)} → "
          f"{parameter_caption(example.final, changed)}", flush=True)


def _retire_replaced_assets(destination, recipes, selected, *, stills_only=False):
    """Remove superseded names only after their replacement pairs are verified."""
    if stills_only:
        return ()
    manifest_path = destination / "manifest.json"
    previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    known = previous.get("examples", {})
    retired = []
    for old, new in (("lead-only", "lead-comparison"), ("lag-only", "lag-comparison")):
        if new not in selected or old not in known:
            continue
        with Image.open(destination / f"{new}.png") as image:
            if image.size != DIMENSIONS:
                raise RuntimeError(f"Incorrect replacement PNG dimensions: {new}")
        _verify_gif(destination / f"{new}.gif", recipes[new])
        for suffix in (".png", ".gif"):
            (destination / f"{old}{suffix}").unlink(missing_ok=True)
        retired.append(old)
    return retired


def _save_manifest(destination, recipes, selected, retired=()):
    path = destination / "manifest.json"
    previous = json.loads(path.read_text()) if path.exists() else {}
    recorded = previous.get("examples", {})
    for name in retired:
        recorded.pop(name, None)
    for name in selected:
        example = recipes[name]
        filenames = {"png": f"{name}.png", "gif": f"{name}.gif"}
        recorded[name] = {
            "activity": example.activity,
            "initial": example.initial, "final": example.final, "still": example.still,
            "static_caption": example.still_caption,
            "axis_limits": {"gif": example.axis_limits, "still": example.still_axis_limits},
            "axis_rationale": example.axis_rationale,
            "duration_ms": round(example.duration_seconds * 1000), "fps": GIF_FPS,
            "endpoint_hold_seconds": ENDPOINT_HOLD_SECONDS,
            "pause_at": list(example.pause_at), "pause_seconds": example.pause_seconds,
            "filenames": filenames,
            "bytes": {kind: (destination / filename).stat().st_size for kind, filename in filenames.items()
                      if (destination / filename).is_file()},
        }
    manifest = dict(schema_version=2, duration_ms=round(GIF_SECONDS*1000),
                    default_duration_ms=round(GIF_SECONDS*1000), fps=GIF_FPS,
                    dimensions=list(DIMENSIONS), endpoint_hold_seconds=ENDPOINT_HOLD_SECONDS,
                    examples=recorded)
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")


def main():
    recipes = examples()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", nargs="+", choices=list(recipes), help="Generate only these activity names")
    parser.add_argument("--stills-only", action="store_true", help="Generate PNGs without the slower GIF export")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "docs" / "assets",
                        help="Asset destination (default: this checkout's docs/assets)")
    arguments = parser.parse_args()
    selected = arguments.only or list(recipes)
    for name in selected:
        generate(recipes[name], name, arguments.output_dir.resolve(), arguments.stills_only)
    retired = _retire_replaced_assets(arguments.output_dir.resolve(), recipes, selected,
                                      stills_only=arguments.stills_only)
    _save_manifest(arguments.output_dir.resolve(), recipes, selected, retired)
    suffixes = (".png",) if arguments.stills_only else (".png", ".gif")
    outputs = [arguments.output_dir / f"{name}{suffix}" for name in selected for suffix in suffixes]
    size = sum(path.stat().st_size for path in outputs)
    print(f"Generated {len(outputs)} assets, {size / 1024**2:.2f} MiB total.")


if __name__ == "__main__":
    main()
