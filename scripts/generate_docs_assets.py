#!/usr/bin/env python3
"""Generate the tutorial's actual numerical examples without a browser.

From the checkout, run ``.venv/bin/python scripts/generate_docs_assets.py``.
Use ``--only pid state-space`` to rebuild selected activities, or
``--stills-only`` for a quick static-image check. Paths resolve relative to this
script, so the command also works from another working directory.

The PNGs show the representative lecture settings below. The three-second GIFs
recompute the same physical models at 30 parameter snapshots, using the same
renderer as the app's recording mode. They do not interpolate plotted curves.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
import os
from pathlib import Path
import sys
from typing import Callable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.dont_write_bytecode = True
os.environ.setdefault("XDG_CACHE_HOME", str(PROJECT_ROOT / ".cache"))
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".cache" / "matplotlib"))

from PIL import Image  # noqa: E402

from control_labs.pid import pid_scene  # noqa: E402
from control_labs.recording import (  # noqa: E402
    TITLES, equation_caption, make_gif, parameter_caption,
)
from control_labs.recording_raster import render_frame  # noqa: E402
from control_labs.recording_scenes import scene_figures  # noqa: E402
from control_labs.state_space import state_space_scene  # noqa: E402


GIF_SECONDS = 3.0
GIF_FPS = 10
DIMENSIONS = (1280, 720)


@dataclass(frozen=True)
class Example:
    activity: str
    initial: dict
    final: dict
    still: dict
    still_caption: str
    renderer: Callable


def _example(activity, initial, final_changes, still_changes, still_caption):
    """Keep one complete parameter schema at both GIF endpoints."""
    renderer = {"pid": pid_scene, "state_space": state_space_scene}.get(activity)
    if renderer is None:
        renderer = lambda values: scene_figures(activity, values)
    return Example(activity, initial, dict(initial, **final_changes),
                   dict(initial, **still_changes), still_caption, renderer)


def examples():
    """Lecture recipes; numerical values use the app's physical units."""
    return {
        "poles": _example(
            "poles",
            dict(family="Second order", constraint="Same natural frequency", zeta=.1,
                 omega=2., comparison=False, kind="Step", horizon=12.),
            dict(zeta=1.2), dict(zeta=.4, comparison=True, other_zeta=.8),
            "Lectures 5–7 · ζ = 0.4 versus ζ = 0.8 at ωₙ = 2 rad/s · unit step · zero initial conditions"),
        "root-locus": _example(
            "root",
            dict(index=3, gain=0., show_rules=True, horizon=4.),
            dict(gain=8.), dict(gain=6.),
            "Lecture 8 · K = 6 · characteristic roots −3, ±j√2 · stability boundary"),
        "bode": _example(
            "bode",
            dict(gain=10., a=.2, add_zero=False, integrator=False,
                 show_asymptote=True, show_phase=False, selected=1.),
            dict(a=5.), dict(a=1.),
            "Lecture 14 · G(s) = 10/(1+s) · probe ω = 1 rad/s · corner magnitude −3 dB relative to DC"),
        "compensation": _example(
            "compensation",
            dict(plant_name="1/(s+1) · PI example", kind="Lead", phi=5., centre=4.,
                 target=2., auto_gain=True, horizon=8.),
            dict(phi=60.), dict(kind="PI", zero=.2, pole=.02, horizon=30.),
            "Lecture 15 · P(s) = 1/(s+1) · PI zero ωᵢ = 0.2 rad/s · target crossover 2 rad/s · Kp ≈ 2.225, Ki ≈ 0.445"),
        "sampling": _example(
            "sampling",
            dict(mode="Map a continuous pole", a=1., interval=.5),
            dict(interval=3.),
            dict(mode="Aliasing and hold", frequency=70., sample_rate=100., duration=.1,
                 show_hold=True, crossover=20.),
            "Lectures 10–13 · 70 Hz and 30 Hz cosines share their 100 Hz samples · zero-order hold shown"),
        "pid": _example(
            "pid",
            dict(kind="PD", mass=1., damping=10., stiffness=20., kp=300., ki=0., kd=0.,
                 horizon=2., comparison=False, overlays=["P"], measure_guides=True),
            dict(kd=10.), dict(kd=10.),
            "Lecture 1 · m = 1 kg, b = 10 N s/m, k = 20 N/m · PD: Kp = 300, Kd = 10 · P overlay: Kp = 300"),
        "state-space": _example(
            "state_space",
            dict(model="Hidden mode", hidden_rate=-.8, input_coupling=0., output_coupling=0.,
                 force=0., x1_initial=1., x2_initial=1., horizon=4.),
            dict(hidden_rate=.8), dict(hidden_rate=2.),
            "Lectures 17–18 · A = diag(−1, 2), B₂ = C₂ = 0 · u = 0 · x(0) = [1, 1]ᵀ · y = x₁"),
    }


def _verify_gif(path):
    """Check the saved artifact rather than assuming encoder settings survived."""
    with Image.open(path) as image:
        if image.size != DIMENSIONS or image.info.get("loop") != 0:
            raise RuntimeError(f"Incorrect GIF dimensions or loop setting: {path}")
        frame_count = image.n_frames
        duration_ms = 0
        for index in range(frame_count):
            image.seek(index)
            duration_ms += image.info.get("duration", 0)
        if frame_count != round(GIF_SECONDS * GIF_FPS) or duration_ms != round(GIF_SECONDS * 1000):
            raise RuntimeError(f"Incorrect GIF frame count or duration: {path}")
    return frame_count, duration_ms


def generate(example, name, destination, stills_only=False):
    destination.mkdir(parents=True, exist_ok=True)
    title = TITLES[example.activity] + "\n" + equation_caption(example.activity, example.still)
    still_path = destination / f"{name}.png"
    render_frame(example.renderer(deepcopy(example.still)), title=title,
                 caption=example.still_caption).save(still_path, optimize=True)
    print(f"{still_path.relative_to(destination)}: {still_path.stat().st_size / 1024:.0f} KiB", flush=True)
    if stills_only:
        return

    gif_title = TITLES[example.activity] + "\n" + equation_caption(example.activity, example.initial)
    gif_path = destination / f"{name}.gif"
    gif_path.write_bytes(make_gif(deepcopy(example.initial), deepcopy(example.final), GIF_SECONDS,
                                  example.renderer, fps=GIF_FPS, title=gif_title))
    frames, duration_ms = _verify_gif(gif_path)
    changed = [key for key in example.initial if example.initial[key] != example.final[key]]
    print(f"{gif_path.relative_to(destination)}: {gif_path.stat().st_size / 1024:.0f} KiB, "
          f"{frames} frames, {duration_ms / 1000:g} s, loop forever\n"
          f"  {parameter_caption(example.initial, changed)} → "
          f"{parameter_caption(example.final, changed)}", flush=True)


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
    suffixes = (".png",) if arguments.stills_only else (".png", ".gif")
    outputs = [arguments.output_dir / f"{name}{suffix}" for name in selected for suffix in suffixes]
    size = sum(path.stat().st_size for path in outputs)
    print(f"Generated {len(outputs)} assets, {size / 1024**2:.2f} MiB total.")


if __name__ == "__main__":
    main()
