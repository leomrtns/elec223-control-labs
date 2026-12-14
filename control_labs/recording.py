"""Snapshot-based, numerically recomputed GIFs for lecture slides."""

from copy import deepcopy
from io import BytesIO
from numbers import Real
import math
import re

import streamlit as st


TITLES = {
    "poles": "Poles and time response",
    "root": "Root-locus construction",
    "bode": "Bode construction",
    "compensation": "Margins and compensation",
    "margin_design": "Bode margin design",
    "gain_margin": "Reading margins after a gain increase",
    "sampling": "Sampling and the z-plane",
    "sampled_feedback": "Sampled feedback",
    "pid": "Mass–spring–damper and PID control",
    "state_space": "State space and hidden modes",
    "observer": "Observer and state feedback",
    "lead_lag": "Lead, lag and PID",
    "analogue_digital": "Analogue signals and digital samples",
}
LABELS = {
    "a": "a", "zeta": "ζ", "omega": "ωₙ (rad/s)",
    "other_zeta": "comparison ζ", "other_omega": "comparison ωₙ (rad/s)",
    "gain": "K", "horizon": "time window (s)", "b": "zero corner (rad/s)",
    "selected": "probe ω (rad/s)", "zero": "zero (rad/s)",
    "pole": "pole (rad/s)", "phi": "maximum lead (°)",
    "centre": "lead frequency (rad/s)", "ratio": "DC boost",
    "target": "target crossover (rad/s)", "interval": "T (s)",
    "frequency": "f (Hz)", "sample_rate": "fₛ (Hz)",
    "duration": "signal window (s)", "crossover": "ωc (rad/s)",
    "kp": "Kp", "ki": "Ki", "kd": "Kd", "mass": "m (kg)",
    "damping": "b (N s/m)", "stiffness": "k (N/m)",
    "phase": "phase (rad)", "amplitude": "amplitude", "filter_time": "derivative filter Tᶠ (s)",
    "reference_frequency": "reference f (Hz)", "candidate_frequency": "candidate f (Hz)",
    "reference_phase": "reference phase (rad)", "candidate_phase": "candidate phase (rad)",
    "controller_rate": "controller pole rate (s⁻¹)", "observer_rate": "observer pole rate (s⁻¹)",
}


def _numeric(value):
    # Integers denote discrete selections (for example the root-locus example).
    return isinstance(value, Real) and not isinstance(value, (bool, int))


def transition_parameters(initial, final, count):
    """Interpolate physical parameters, keeping model choices fixed.

    Values are interpolated, never plotted curves: the renderer must solve the
    model again for every resulting parameter set. Endpoints are preserved.
    """
    if count < 2:
        raise ValueError("An animation needs at least two frames.")
    if initial.keys() != final.keys():
        raise ValueError("Use the same model and experiment for both snapshots.")
    changing = []
    for key, start in initial.items():
        end = final[key]
        if _numeric(start) and _numeric(end):
            if not (math.isfinite(float(start)) and math.isfinite(float(end))):
                raise ValueError("Snapshot parameters must be finite.")
            if start != end:
                changing.append(key)
        elif type(start) is not type(end) or start != end:
            label = LABELS.get(key, key.replace("_", " "))
            raise ValueError(f"Keep {label} the same in both snapshots; change numerical controls instead.")
    if not changing:
        raise ValueError("Move a numerical control before capturing the final snapshot.")
    result = []
    for frame in range(count):
        fraction = frame / (count - 1)
        values = deepcopy(initial)
        for key in changing:
            values[key] = (1 - fraction) * initial[key] + fraction * final[key]
        result.append(values)
    result[0], result[-1] = deepcopy(initial), deepcopy(final)
    return result


def parameter_caption(values, changed):
    """Keep every swept parameter and its current value on the exported image."""
    return "   ·   ".join(
        f"{LABELS.get(key, key.replace('_', ' '))} = {values[key]:.4g}"
        for key in changed
    )


def snapshot_parameters(activity, params):
    """Keep independent controls, rather than interpolating derived readouts."""
    values = deepcopy(params)
    if activity == "poles" and values.get("family") != "First order":
        if not values.get("comparison", True):
            values.pop("other_zeta", None)
            values.pop("other_omega", None)
        elif values.get("constraint") == "Same natural frequency":
            values.pop("other_omega", None)
        else:
            values.pop("other_zeta", None)
    if activity == "compensation":
        if values.get("auto_gain", True):
            values.pop("gain", None)
        else:
            values.pop("target", None)
        if values.get("kind") == "Lead":
            values.pop("zero", None)
            values.pop("pole", None)
        elif values.get("kind") == "Lag":
            values.pop("pole", None)
        elif values.get("kind") == "Proportional":
            values.pop("zero", None)
            values.pop("pole", None)
        if values.get("kind") != "Lead":
            values.pop("phi", None)
            values.pop("centre", None)
        if values.get("kind") != "Lag":
            values.pop("ratio", None)
    if activity == "bode" and not values.get("add_zero", False):
        values.pop("b", None)
        values.pop("rhp", None)
    return values


def equation_caption(activity, values):
    """A permanent model label for slide exports, independent of hover text."""
    if activity == "poles":
        return ("G(s) = 1/(s + a)" if values.get("family") == "First order" else
                "G(s) = ωₙ²/(s² + 2ζωₙs + ωₙ²)")
    if activity == "root":
        from .teaching import LOCUS_EXAMPLES
        example = LOCUS_EXAMPLES[int(values.get("index", 0))]
        return f"L(s) = K · {example.formula}; characteristic equation: D(s) + KN(s) = 0"
    if activity == "bode":
        numerator = "K"
        if values.get("add_zero"):
            numerator += "(1 − s/b)" if values.get("rhp") else "(1 + s/b)"
        denominator = "s(1 + s/a)" if values.get("integrator") else "(1 + s/a)"
        return f"G(s) = {numerator}/{denominator}"
    if activity == "compensation":
        kind = values.get("kind", "PI")
        shape = {"PI": "K(1 + ωᵢ/s)", "Lead": "K(1 + s/z)/(1 + s/p), z < p",
                 "Lag": "K(s + z)/(s + p), p < z", "Proportional": "K"}[kind]
        return f"C(s) = {shape}; closed-loop T(s) = C(s)P(s)/(1 + C(s)P(s))"
    if activity == "margin_design":
        if values["experiment"] in ("Lead at 2 rad/s", "Lead and lag at 2 rad/s"):
            return "P(s) = 1/[s(1 + s/2)(1 + s/8)] · Gain crossover held at 2 rad/s"
        shape = "K(s + z)/(s + p)" if values["experiment"].startswith("Lag") else "K(1 + s/z)/(1 + s/p)"
        return f"P(s) = 1/(s + 1)³ · C(s) = {shape} · Unity negative feedback"
    if activity == "gain_margin":
        return "G(s) = 1/(s³ + 3s² + 4s + 2) · Loop L(s) = K G(s)"
    if activity == "sampled_feedback":
        pole = "z² − az + bK = 0 with one-tick delay" if values.get("delay") else "z = a − bK"
        return f"dy/dt = −2y + u · a = exp(−2T), b = (1 − a)/2 · {pole}"
    if activity == "observer":
        return "q̈ + 3q̇ + 2q = u, y = q · u = −Kx̂ · Estimation-error dynamics: A − LC"
    if activity == "sampling":
        if values.get("mode") == "Map a continuous pole":
            return "s = −a; z exact = exp(sT); z FE = 1 + sT; z BE = 1/(1 − sT); z trap = (1 + sT/2)/(1 − sT/2)"
        return "x(t) = cos(2πft); x[k] = cos(2πfk/fₛ); T = 1/fₛ"
    if activity == "pid":
        if values.get("kind") == "Open loop":
            return "m q̈ + b q̇ + kq = u; P(s) = 1/(ms² + bs + k); unit force input, u = 1 N"
        return "m q̈ + b q̇ + kq = u; u = Kp·e + Ki·∫e dt + Kd·de/dt; e = r − q"
    if activity == "state_space":
        return "dx/dt = Ax + Bu; y = Cx + Du; x(0) = [x₁(0), x₂(0)]ᵀ"
    if activity == "lead_lag":
        shape = ("K(1 + s/z)/(1 + s/p), z < p" if values.get("family", "Lead") == "Lead"
                 else "K(s + z)/(s + p), p < z")
        return f"C(s) = {shape}; P(s) = 1/(ms² + bs + k); T(s) = CP/(1 + CP)"
    if activity == "analogue_digital":
        return "xr(t) = A sin(2πfrt + φr); xc(t) = A sin(2πfct + φc); xhold(t) = xr[n], nT ≤ t < (n+1)T"
    return ""


def recording_title(activity, values):
    if activity == "margin_design":
        return values["experiment"]
    if activity == "lead_lag":
        return values.get("family", "Lead") + " with P and " + values.get("comparator", "PID")
    return TITLES.get(activity, activity.replace("_", " ").title())


def make_gif(initial, final, duration, renderer, *, fps=10, title="Control laboratory", progress=None,
             endpoint_hold=0., pause_at=(), pause_seconds=.8):
    """Return a fixed-viewport looping GIF of exactly ``duration`` seconds.

    ``endpoint_hold`` adds a pause at each endpoint within that total duration;
    it does not extend playback. Equal endpoint frames are encoded as a longer
    duration instead of repeatedly solving and rendering the same model.
    ``pause_at`` pins selected fractions of the parameter sweep exactly and
    reserves additional viewing time there within the chosen total duration.
    """
    from PIL import Image
    from .recording_raster import render_frame, scene_bounds

    if not math.isfinite(duration) or not 3 <= duration <= 15:
        raise ValueError("Choose a GIF duration between 3 and 15 seconds.")
    if not 1 <= fps <= 20:
        raise ValueError("Choose a frame rate between 1 and 20 fps.")
    if not math.isfinite(endpoint_hold) or endpoint_hold < 0:
        raise ValueError("Endpoint hold must be a finite nonnegative duration.")
    pause_at = sorted(set(pause_at))
    if any(not math.isfinite(value) or not 0 < value < 1 for value in pause_at):
        raise ValueError("Pause positions must lie strictly within the parameter sweep.")
    if not math.isfinite(pause_seconds) or pause_seconds < 0:
        raise ValueError("Pause duration must be finite and nonnegative.")
    scheduled_count = round(duration * fps)
    hold_frames = round(endpoint_hold * fps)
    pause_frames = round(pause_seconds * fps) if pause_at else 0
    count = scheduled_count - 2 * hold_frames - len(pause_at) * pause_frames
    if count < 2:
        raise ValueError("Endpoint and interior pauses must leave time for at least two moving frames.")
    parameters = transition_parameters(initial, final, count)
    changed = [k for k in initial if _numeric(initial[k]) and initial[k] != final[k]]
    pause_indices = []
    for fraction in pause_at:
        if count < 3:
            raise ValueError("Interior pauses need at least one interior frame.")
        index = min(range(1, count - 1), key=lambda i: abs(i/(count - 1) - fraction))
        if index in pause_indices:
            raise ValueError("Space pause positions further apart or increase the GIF duration.")
        pause_indices.append(index)
        for key in changed:
            parameters[index][key] = (1 - fraction)*initial[key] + fraction*final[key]
    scenes = []
    for i, values in enumerate(parameters):
        scenes.append(renderer(values))
        if progress:
            progress(0.25 * (i + 1) / count)
    bounds = scene_bounds(scenes)

    def raster(index):
        caption = parameter_caption(parameters[index], changed)
        return render_frame(scenes[index], title=title, caption=caption, bounds=bounds)

    # A shared palette prevents colour flicker between frames. Sample endpoints
    # and midpoint, then quantize each frame immediately to keep memory bounded.
    indices = sorted({0, count // 2, count - 1})
    samples = {i: raster(i) for i in indices}
    first = samples[0]
    palette_source = Image.new("RGB", (first.width, first.height * len(indices)), "white")
    for row, index in enumerate(indices):
        palette_source.paste(samples[index], (0, first.height * row))
    palette = palette_source.quantize(colors=256)
    images = []
    for i in range(count):
        frame = samples.pop(i) if i in samples else raster(i)
        images.append(frame.quantize(palette=palette, dither=Image.Dither.NONE))
        if progress:
            progress(0.25 + 0.75 * (i + 1) / count)
    # GIF time is quantized to 10 ms. Distribute rounding across frames so the
    # total duration matches the selected length rather than accumulating error.
    ticks = round(duration * 100)
    scheduled = [10 * (round((i + 1) * ticks / scheduled_count) - round(i * ticks / scheduled_count))
                 for i in range(scheduled_count)]
    if pause_at:
        durations = scheduled[:count]
        cursor = count
        for index, extra in [(0, hold_frames), (count - 1, hold_frames),
                             *((index, pause_frames) for index in pause_indices)]:
            durations[index] += sum(scheduled[cursor:cursor + extra])
            cursor += extra
    elif hold_frames:
        durations = scheduled[hold_frames:-hold_frames]
        durations[0] += sum(scheduled[:hold_frames])
        durations[-1] += sum(scheduled[-hold_frames:])
    else:
        durations = scheduled
    output = BytesIO()
    images[0].save(output, format="GIF", save_all=True, append_images=images[1:],
                   duration=durations, loop=0, optimize=False, disposal=2)
    return output.getvalue()


def recording_panel(activity, params, renderer=None):
    """Offer persistent, per-activity snapshots after the activity controls."""
    st.sidebar.divider()
    mode = st.sidebar.radio("Mode", ["Explore", "Record GIF"], key="recording_mode")
    if mode != "Record GIF":
        return
    if renderer is None:
        from .recording_scenes import scene_figures
        renderer = lambda values: scene_figures(activity, values)
    params = snapshot_parameters(activity, params)
    key = f"recording_snapshots_{activity}"
    if key not in st.session_state:
        st.session_state[key] = {}
    snapshots = st.session_state[key]
    st.sidebar.caption("1. Capture the initial state. 2. Move numerical controls. "
                       "3. Capture the final state. Keep the same model, input and display options.")
    for which in ("initial", "final"):
        if st.sidebar.button(f"Capture {which} state", key=f"capture_{which}_{activity}"):
            snapshots[which] = deepcopy(params)
            # A previous export must never silently stand for newly captured states.
            snapshots.pop("gif", None)
    captured = [name for name in ("initial", "final") if name in snapshots]
    st.sidebar.caption("Captured: " + (", ".join(captured) if captured else "none yet"))
    if captured:
        with st.sidebar.expander("Review captured parameters"):
            for name in captured:
                st.write(name.capitalize())
                st.json({LABELS.get(k, k.replace("_", " ")): v
                         for k, v in snapshots[name].items()})
    default_duration = 15.0 if activity == "analogue_digital" else 8.0
    duration = st.sidebar.slider("GIF duration (s)", 3.0, 15.0, default_duration, 0.5,
                                 key=f"gif_duration_{activity}")
    st.sidebar.caption("1280 × 720 · 5 frames/s · looping GIF with endpoint pauses. Axes stay fixed; "
                       "equations, labels and swept values stay visible. "
                       "Playback time is separate from the signal’s time axis.")
    if st.sidebar.button("Create GIF", key=f"create_gif_{activity}",
                         disabled=len(captured) < 2):
        try:
            transition_parameters(snapshots["initial"], snapshots["final"], 2)
        except ValueError as error:
            st.sidebar.warning(str(error))
        else:
            bar = st.progress(0.0, text="Rendering lecture GIF…")
            try:
                pause_at = ()
                if activity == "analogue_digital" and duration >= 10:
                    from .analogue_digital import aliasing_pause_fractions
                    pause_at = aliasing_pause_fractions(snapshots["initial"], snapshots["final"])
                data = make_gif(snapshots["initial"], snapshots["final"], duration,
                                renderer, title=recording_title(activity, snapshots["initial"])
                                + "\n" + equation_caption(activity, snapshots["initial"]),
                                progress=lambda value: bar.progress(value), fps=5, endpoint_hold=.8,
                                pause_at=pause_at)
                snapshots["gif"] = (duration, data)
            except (ValueError, ArithmeticError, RuntimeError) as error:
                st.error(f"The selected sweep could not be rendered: {error}")
            finally:
                bar.empty()
    export = snapshots.get("gif")
    if export is not None:
        saved_duration, data = export
        if saved_duration != duration:
            st.sidebar.info("Duration changed. Create the GIF again to use the new length.")
        else:
            filename = re.sub(r"[^a-z0-9_-]", "_", activity.lower()) + ".gif"
            st.sidebar.download_button("Download GIF", data=data, file_name=filename,
                                       mime="image/gif", key=f"download_gif_{activity}")
            with st.expander("Preview generated GIF", expanded=True):
                st.image(data)
                st.code(f"![{TITLES.get(activity, 'Control example')}]({filename})", language="markdown")
