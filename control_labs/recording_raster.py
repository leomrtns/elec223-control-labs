"""Slide-friendly rasterisation of the app's numerical Plotly scenes.

The supported subset is intentionally the subset used by the activities: scatter
lines and markers, Cartesian subplots, guide shapes and text annotations. This
keeps GIF export local and avoids a browser or a second plotting dependency.
"""

from __future__ import annotations

import html
import re
import textwrap
from collections import defaultdict
from threading import RLock

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Ellipse, Rectangle
from matplotlib.transforms import blended_transform_factory
from PIL import Image


_DRAW_LOCK = RLock()
_COLORS = ("#16798c", "#ba543b", "#7352a2", "#617b31")
_DASHES = {"dash": "--", "dot": ":", "dashdot": "-.", "longdash": "--"}
Bounds = dict[tuple[int, str], tuple[float, float]]


def _text(value) -> str:
    """Convert Plotly's small HTML label vocabulary to printable text."""
    value = str(value or "")
    value = re.sub(r"<br\s*/?>", "\n", value, flags=re.I)
    superscripts = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
    subscripts = str.maketrans("0123456789+-", "₀₁₂₃₄₅₆₇₈₉₊₋")
    value = re.sub(r"<sup>(.*?)</sup>", lambda m: m[1].translate(superscripts)
                   if re.fullmatch(r"[0123456789+−-]+", m[1]) else m[1], value, flags=re.I)
    value = re.sub(r"<sub>(.*?)</sub>", lambda m: m[1].translate(subscripts)
                   if re.fullmatch(r"[0123456789+−-]+", m[1]) else m[1], value, flags=re.I)
    value = value.replace("𝒞", "C").replace("𝒪", "O")
    return html.unescape(re.sub(r"<[^>]+>", "", value))


def _values(values) -> np.ndarray:
    if values is None:
        return np.array([], dtype=float)
    try:
        return np.asarray(values, dtype=float).reshape(-1)
    except (TypeError, ValueError):
        return np.array([], dtype=float)


def _axis(layout, reference):
    return layout.get(reference[0] + "axis" + reference[1:], {})


def _axis_refs(figure):
    refs = set()
    for trace in figure.data:
        refs.add((getattr(trace, "xaxis", None) or "x", getattr(trace, "yaxis", None) or "y"))
    return sorted(refs or {("x", "y")})


def _limits(low, high, logarithmic=False):
    if not np.isfinite(low) or not np.isfinite(high):
        return (0.1, 10.0) if logarithmic else (-1.0, 1.0)
    if logarithmic:
        low, high = np.log10([low, high])
    if high <= low:
        pad = max(abs(low) * 0.06, 0.1 if logarithmic else 0.5)
    else:
        pad = (high - low) * 0.07
    result = (low - pad, high + pad)
    return tuple(float(x) for x in (np.power(10.0, result) if logarithmic else result))


def scene_bounds(all_frames) -> Bounds:
    """Return data-space limits shared by every frame of the same scene.

    Nonfinite samples and nonpositive values on log axes are ignored. Domain
    coordinates of guide lines do not affect the data bounds. Linked Plotly axes
    receive identical limits, including the shared frequency axes of Bode plots.
    """
    extrema = defaultdict(lambda: [float("inf"), -float("inf")])
    explicit = {}
    settings = {}
    matches = {}

    def collect(index, reference, values):
        values = _values(values)
        values = values[np.isfinite(values)]
        if settings.get((index, reference), {}).get("type") == "log":
            values = values[values > 0]
        if values.size:
            limit = extrema[(index, reference)]
            limit[0] = min(limit[0], float(values.min()))
            limit[1] = max(limit[1], float(values.max()))

    for figures in all_frames:
        for index, figure in enumerate(figures):
            layout = figure.layout.to_plotly_json()
            for xref, yref in _axis_refs(figure):
                for reference in (xref, yref):
                    settings[(index, reference)] = axis = _axis(layout, reference)
                    if axis.get("range") is not None and axis.get("autorange") is not True:
                        values = _values(axis["range"])
                        if values.size == 2 and np.isfinite(values).all():
                            if axis.get("type") == "log":
                                values = np.power(10., values)
                            if np.isfinite(values).all():
                                previous = explicit.get((index, reference), values)
                                explicit[(index, reference)] = [min(*previous, *values),
                                                                 max(*previous, *values)]
                    if axis.get("matches"):
                        matches[(index, reference)] = (index, axis["matches"])
                    extrema[(index, reference)]
            for trace in figure.data:
                for dimension in ("x", "y"):
                    reference = getattr(trace, dimension + "axis", None) or dimension
                    collect(index, reference, getattr(trace, dimension, None))
            for shape in layout.get("shapes", []):
                for dimension in ("x", "y"):
                    reference = shape.get(dimension + "ref", dimension)
                    if reference != "paper" and "domain" not in reference:
                        collect(index, reference, [shape.get(dimension + "0"), shape.get(dimension + "1")])

    # A documentation viewport is intentional: respect its range even when
    # contextual asymptotes or off-band frequency data extend much further.
    # Linked subplots inherit that same viewport, not their off-band data limits.
    for _ in range(len(matches) + 1):
        for left, right in matches.items():
            if left in explicit or right in explicit:
                low, high = explicit.get(left, explicit.get(right))
                other_low, other_high = explicit.get(right, (low, high))
                explicit[left] = explicit[right] = [min(low, other_low), max(high, other_high)]
    extrema.update(explicit)
    # A small union is enough here: scenes have at most a few Cartesian axes.
    for _ in range(len(matches) + 1):
        for left, right in matches.items():
            lo = min(extrema[left][0], extrema[right][0])
            hi = max(extrema[left][1], extrema[right][1])
            extrema[left] = [lo, hi]
            extrema[right] = [lo, hi]
    return {key: tuple(map(float, explicit[key])) if key in explicit else
            _limits(*values, settings.get(key, {}).get("type") == "log")
            for key, values in extrema.items()}


def _color(value, default="#16798c"):
    if not isinstance(value, str):
        return default
    match = re.fullmatch(r"rgba?\(([^)]+)\)", value)
    if match:
        parts = [float(x) for x in match.group(1).split(",")]
        return tuple(x / 255 for x in parts[:3]) + (parts[3] if len(parts) > 3 else 1.0,)
    return value


def _panels(count):
    if count == 1:
        return [(0.085, 0.22, 0.855, 0.54)]
    if count == 2:
        return [(0.075, 0.22, 0.385, 0.54), (0.575, 0.22, 0.385, 0.54)]
    if count == 3:
        return [(0.075, 0.22, 0.385, 0.54), (0.575, 0.60, 0.385, 0.16),
                (0.575, 0.24, 0.385, 0.20)]
    columns = 2
    rows = int(np.ceil(count / columns))
    return [(0.075 + 0.5 * (i % columns), 0.18 + (rows - i // columns - 1) * 0.58 / rows,
             0.385, 0.43 / rows) for i in range(count)]


def _wrap_title(value, renderer, available_width):
    """Keep model subtitles separate and fit dynamic values into their panel."""
    font = FontProperties(size=11, weight="bold")
    lines = []
    for paragraph in _text(value).splitlines():
        current = ""
        for word in paragraph.split():
            candidate = (current + " " + word).strip()
            measured_width = renderer.get_text_width_height_descent(candidate, font, ismath=False)[0]
            if current and measured_width > available_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
    return "\n".join(lines)


def _draw_shapes(axis, shapes, xref, yref):
    for shape in shapes:
        shape_xref = shape.get("xref", "x")
        shape_yref = shape.get("yref", "y")
        if shape_xref.replace(" domain", "") not in (xref, "paper"):
            continue
        if shape_yref.replace(" domain", "") not in (yref, "paper"):
            continue
        x_domain = "domain" in shape_xref or shape_xref == "paper"
        y_domain = "domain" in shape_yref or shape_yref == "paper"
        transform = blended_transform_factory(axis.transAxes if x_domain else axis.transData,
                                               axis.transAxes if y_domain else axis.transData)
        values = [shape.get(key) for key in ("x0", "x1", "y0", "y1")]
        if any(value is None for value in values):
            continue
        x0, x1, y0, y1 = values
        line = shape.get("line", {})
        color = _color(line.get("color"), "#9ca3af")
        width = line.get("width", 1.0)
        style = _DASHES.get(line.get("dash"), "-")
        alpha = shape.get("opacity", 1.0)
        if shape.get("type", "rect") == "line":
            axis.plot([x0, x1], [y0, y1], color=color, linewidth=width, linestyle=style,
                      alpha=alpha, transform=transform, zorder=1)
        else:
            patch_type = Ellipse if shape.get("type") == "circle" else Rectangle
            location = ((x0 + x1) / 2, (y0 + y1) / 2) if patch_type is Ellipse else (x0, y0)
            patch = patch_type(location, x1 - x0, y1 - y0, edgecolor=color,
                               facecolor=_color(shape.get("fillcolor"), "none"),
                               linewidth=width, linestyle=style, alpha=alpha,
                               transform=transform, zorder=0)
            axis.add_patch(patch)


def _draw_trace(axis, trace, index):
    x, y = _values(getattr(trace, "x", None)), _values(getattr(trace, "y", None))
    if x.size != y.size or x.size == 0 or getattr(trace, "visible", None) in (False, "legendonly"):
        return
    mode = getattr(trace, "mode", None) or "lines"
    line = getattr(trace, "line", None)
    marker = getattr(trace, "marker", None)
    line_color = _color(getattr(line, "color", None), _COLORS[index % len(_COLORS)])
    symbol = getattr(marker, "symbol", None)
    if not isinstance(symbol, str):
        symbol = "circle"
    markers = {"x": "x", "cross": "+", "square": "s", "diamond": "D", "triangle-up": "^"}
    marker_symbol = markers.get(symbol, "o") if "markers" in mode else None
    linewidth = getattr(line, "width", None)
    marker_size = getattr(marker, "size", None)
    if not isinstance(marker_size, (float, int)):
        marker_size = 6
    style = _DASHES.get(getattr(line, "dash", None), "-") if "lines" in mode else "None"
    label = _text(getattr(trace, "name", None)) if getattr(trace, "showlegend", None) is not False else "_nolegend_"
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = np.where(mask, x, np.nan), np.where(mask, y, np.nan)
    axis.plot(x, y, color=line_color, linestyle=style, linewidth=(linewidth or 2) * 0.65,
              marker=marker_symbol, markersize=min(marker_size * 0.6, 8),
              markerfacecolor="none" if "open" in symbol else _color(getattr(marker, "color", None), line_color),
              markeredgecolor=_color(getattr(marker, "color", None), line_color),
              drawstyle={"hv": "steps-post", "vh": "steps-pre"}.get(getattr(line, "shape", None), "default"),
              label=label, alpha=getattr(trace, "opacity", None) or 1.0, zorder=3)


def render_frame(figures, *, title, caption, bounds=None, width=1280, height=720) -> Image.Image:
    """Draw one labelled RGB frame, with optional limits from :func:`scene_bounds`."""
    if not figures:
        raise ValueError("A recording needs at least one figure")
    if width < 320 or height < 240:
        raise ValueError("Recording dimensions must be at least 320 × 240")
    if bounds is None:
        bounds = scene_bounds([figures])
    with _DRAW_LOCK:
        canvas_figure = Figure(figsize=(width / 100, height / 100), dpi=100, facecolor="white")
        canvas = FigureCanvasAgg(canvas_figure)
        title_lines = _text(title).splitlines()
        canvas_figure.text(0.5, 0.965, title_lines[0] if title_lines else "", ha="center", va="top",
                           fontsize=18, fontweight="bold")
        if len(title_lines) > 1:
            subtitle = "\n".join(textwrap.wrap(" · ".join(title_lines[1:]), width=150,
                                                break_long_words=False, break_on_hyphens=False))
            canvas_figure.text(0.5, 0.913, subtitle, ha="center", va="top", fontsize=10.5)
        caption_lines = textwrap.wrap(_text(caption), width=140, break_long_words=False, break_on_hyphens=False)
        caption_size = min(10, 31 / max(len(caption_lines), 1))
        canvas_figure.text(0.5, 0.075, "\n".join(caption_lines), ha="center", va="top",
                           fontsize=caption_size, color="#263545", linespacing=1.25)

        for index, (figure, panel) in enumerate(zip(figures, _panels(len(figures)))):
            layout = figure.layout.to_plotly_json()
            left, bottom, panel_width, panel_height = panel
            panel_title = _text(layout.get("title", {}).get("text", ""))
            if panel_title:
                canvas_figure.text(left + panel_width / 2, bottom + panel_height + 0.04,
                                   _wrap_title(panel_title, canvas.get_renderer(), panel_width * width - 8),
                                   ha="center", va="bottom",
                                   fontsize=11, fontweight="bold")
            axes = {}
            for xref, yref in _axis_refs(figure):
                x_settings, y_settings = _axis(layout, xref), _axis(layout, yref)
                x_domain = x_settings.get("domain", [0, 1])
                y_domain = y_settings.get("domain", [0, 1])
                axis = canvas_figure.add_axes([left + panel_width * x_domain[0],
                                              bottom + panel_height * y_domain[0],
                                              panel_width * (x_domain[1] - x_domain[0]),
                                              panel_height * (y_domain[1] - y_domain[0])])
                axes[(xref, yref)] = axis
                if x_settings.get("type") == "log":
                    axis.set_xscale("log")
                if y_settings.get("type") == "log":
                    axis.set_yscale("log")
                axis.set_xlim(bounds.get((index, xref), (0.1, 10) if x_settings.get("type") == "log" else (-1, 1)))
                axis.set_ylim(bounds.get((index, yref), (0.1, 10) if y_settings.get("type") == "log" else (-1, 1)))
                if y_settings.get("scaleanchor"):
                    # Expand the narrower data range before imposing equal
                    # physical scales. Otherwise all-real PID poles collapse
                    # the entire pole plane into a few unreadable pixels.
                    ratio = float(y_settings.get("scaleratio", 1))
                    xlow, xhigh = axis.get_xlim()
                    ylow, yhigh = axis.get_ylim()
                    data_width, data_height = xhigh - xlow, yhigh - ylow
                    pixel_width = panel_width * (x_domain[1] - x_domain[0]) * width
                    pixel_height = panel_height * (y_domain[1] - y_domain[0]) * height
                    desired_height = pixel_height * data_width / (ratio * pixel_width)
                    if data_height < desired_height:
                        centre = (ylow + yhigh) / 2
                        axis.set_ylim(centre - desired_height / 2, centre + desired_height / 2)
                    else:
                        desired_width = ratio * pixel_width * data_height / pixel_height
                        centre = (xlow + xhigh) / 2
                        axis.set_xlim(centre - desired_width / 2, centre + desired_width / 2)
                    axis.set_aspect(ratio, adjustable="box")
                axis.set_xlabel(_text(x_settings.get("title", {}).get("text", "")), fontsize=10)
                axis.set_ylabel(_text(y_settings.get("title", {}).get("text", "")), fontsize=10)
                axis.tick_params(labelsize=8, labelbottom=x_settings.get("showticklabels", True))
                axis.grid(True, alpha=0.2)
                axis.spines[["top", "right"]].set_visible(False)
                axis.set_axisbelow(True)
                _draw_shapes(axis, layout.get("shapes", []), xref, yref)
            for trace_index, trace in enumerate(figure.data):
                reference = (getattr(trace, "xaxis", None) or "x", getattr(trace, "yaxis", None) or "y")
                _draw_trace(axes[reference], trace, trace_index)

            handles, labels = [], []
            for axis in axes.values():
                new_handles, new_labels = axis.get_legend_handles_labels()
                for handle, label in zip(new_handles, new_labels):
                    if label and label not in labels:
                        handles.append(handle)
                        labels.append(label)
            if labels:
                short_labels = ["\n".join(textwrap.wrap(label, width=37)) for label in labels]
                if len(figures) == 3 and index > 0:
                    next(iter(axes.values())).legend(handles, short_labels, loc="upper right", fontsize=7,
                                                      framealpha=0.85, handlelength=1.5)
                else:
                    canvas_figure.legend(handles, short_labels, loc="upper center",
                                         bbox_to_anchor=(left + panel_width / 2, bottom - 0.075),
                                         fontsize=8, frameon=False, ncol=1 if len(labels) < 3 else 2,
                                         handlelength=2, columnspacing=0.8, borderaxespad=0)
            for annotation in layout.get("annotations", []):
                if not annotation.get("text"):
                    continue
                xref, yref = annotation.get("xref", "x"), annotation.get("yref", "y")
                if xref == "paper" and yref == "paper" and 0 <= annotation.get("y", 0) <= 1:
                    horizontal = {"left": "left", "right": "right"}.get(annotation.get("xanchor"), "center")
                    vertical = {"top": "top", "middle": "center", "bottom": "bottom"}.get(annotation.get("yanchor"), "bottom")
                    background = None
                    if annotation.get("bgcolor"):
                        background = dict(facecolor=_color(annotation["bgcolor"], "white"),
                                          edgecolor=_color(annotation.get("bordercolor"), "none"),
                                          linewidth=annotation.get("borderwidth", 0),
                                          boxstyle="square,pad=0.25")
                    canvas_figure.text(left + panel_width * annotation.get("x", .5),
                                       bottom + panel_height * annotation.get("y", 1),
                                       _text(annotation["text"]), ha=horizontal, va=vertical, fontsize=8,
                                       color=_color(annotation.get("font", {}).get("color"), "#263545"),
                                       bbox=background)
                elif (xref, yref) in axes:
                    axes[(xref, yref)].annotate(_text(annotation["text"]),
                                               (annotation.get("x", 0), annotation.get("y", 0)), fontsize=8)
            # Frame-local warnings remain visible even when Plotly places them
            # just outside the chart, such as shortened unstable response windows.
            warnings = [_text(a.get("text")) for a in layout.get("annotations", [])
                        if a.get("text") and a.get("xref") == "paper" and a.get("y", 0) > 1]
            if warnings:
                canvas_figure.text(left + panel_width / 2, bottom + panel_height + 0.01,
                                   " · ".join(warnings), ha="center", va="bottom", fontsize=8,
                                   color="#9e3c29")
        canvas.draw()
        result = Image.fromarray(np.asarray(canvas.buffer_rgba())[:, :, :3].copy())
        canvas_figure.clear()
        return result
