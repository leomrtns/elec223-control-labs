"""Check tutorial links, published media, and executable Python examples.

Run with the development environment from any directory. MATLAB examples are
reviewed documentation; this checker does not claim to execute MATLAB.
"""

from pathlib import Path
import json
import os
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ACTIVITIES = ("pid", "poles", "root-locus", "bode", "compensation", "sampling", "state-space", "lead-lag", "aliasing")
TUTORIALS = (*ACTIVITIES, "margin-design", "lead-lag-ramp", "sampled-feedback", "observer")
MEDIA_EXAMPLES = (*ACTIVITIES, "pid-p", "pid-i", "pid-d", "pid-pi", "pid-id", "pid-pid", "lead-comparison", "lag-comparison",
                  "margin-design-lead-dc", "margin-design-lead-crossover", "margin-design-lag",
                  "lect14-gain-margins", "lect16-lead", "lect16-lead-lag", "sampled-feedback", "observer")


def check_links():
    count = 0
    for page in DOCS.rglob("*.md"):
        text = page.read_text(encoding="utf-8")
        # Code examples are not rendered links; leave their strings alone.
        text = re.sub(r"(?ms)^```[^\n]*\n.*?^```\s*$", "", text)
        text = re.sub(r"`+[^`\n]+`+", "", text)
        for match in re.finditer(r"!?\[[^\]]*\]\(([^\s)]+)(?:\s+\"[^\"]*\")?\)", text):
            url = urlsplit(match.group(1))
            if url.scheme or url.netloc or not url.path:
                continue
            path = unquote(url.path)
            target = ((DOCS / path.lstrip("/")) if path.startswith("/") else page.parent / path).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                raise ValueError(f"Broken local link in {page.relative_to(ROOT)}: {path}")
            count += 1
    print(f"Local Markdown links and image references: {count} passed")


def check_media():
    manifest = json.loads((DOCS / "assets" / "manifest.json").read_text(encoding="utf-8"))
    if (manifest.get("schema_version") != 2 or manifest.get("default_duration_ms") != 8000
            or manifest.get("fps") != 5 or manifest.get("dimensions") != [1280, 720]
            or set(manifest.get("examples", {})) != set(MEDIA_EXAMPLES)):
        raise ValueError(f"Media manifest must cover all {len(MEDIA_EXAMPLES)} tutorial examples and their playback settings.")
    for name in MEDIA_EXAMPLES:
        entry = manifest["examples"][name]
        expected_duration = entry.get("duration_ms", manifest["default_duration_ms"])
        expected_fps = entry.get("fps", manifest["fps"])
        for extension in ("png", "gif"):
            path = DOCS / "assets" / f"{name}.{extension}"
            if (entry.get("filenames", {}).get(extension) != path.name
                    or entry.get("bytes", {}).get(extension) != path.stat().st_size):
                raise ValueError(f"Media file disagrees with its recorded recipe: {path.name}")
            with Image.open(path) as image:
                if image.size != (1280, 720):
                    raise ValueError(f"Unexpected figure size: {path.name}: {image.size}")
                if extension == "gif":
                    if not 2 <= image.n_frames <= round(expected_duration/1000*expected_fps) or image.info.get("loop") != 0:
                        raise ValueError(f"Unexpected animation frames or loop setting: {path.name}")
                    milliseconds = 0
                    first_duration = image.info["duration"]
                    for frame in range(image.n_frames):
                        image.seek(frame)
                        image.load()
                        milliseconds += image.info["duration"]
                    if milliseconds != expected_duration:
                        raise ValueError(f"Unexpected animation playback duration: {path.name}")
                    if first_duration < 800 or image.info["duration"] < 800:
                        raise ValueError(f"Missing readable endpoint pauses: {path.name}")
                else:
                    image.verify()
    count = len(MEDIA_EXAMPLES)
    print(f"Published media: {count} PNGs and {count} GIFs with recorded durations and endpoint pauses passed")


def check_motion():
    """Check changing numerical traces, not merely a changing caption.

    Compare endpoint traces in the fixed physical viewport. A symmetric nearest
    point distance detects pole motion and changes in response shape even when
    numerical solvers use different sample counts. Empty/off-screen traces and
    the log-axis origin do not establish visible motion.
    """
    import numpy as np
    from scipy.spatial import cKDTree
    from generate_docs_assets import _figures, examples
    from control_labs.recording_raster import scene_bounds

    for name, example in examples().items():
        first, last = (_figures(example, values) for values in (example.initial, example.final))
        bounds = scene_bounds([first, last])

        def normalized_points(figure, trace, index):
            axes = [getattr(trace, dimension+"axis", None) or dimension for dimension in ("x", "y")]
            columns = [np.asarray(getattr(trace, dimension, []), dtype=float).reshape(-1)
                       for dimension in ("x", "y")]
            if len(columns[0]) != len(columns[1]) or not len(columns[0]):
                return np.empty((0, 2))
            points = np.column_stack(columns)
            mask = np.isfinite(points).all(axis=1)
            for dimension, reference in enumerate(axes):
                low, high = bounds[(index, reference)]
                mask &= (points[:, dimension] >= low) & (points[:, dimension] <= high)
                setting = getattr(figure.layout, reference[0]+"axis"+reference[1:])
                if setting.type == "log":
                    mask &= points[:, dimension] > 0
                    points[:, dimension] = np.log10(np.maximum(points[:, dimension], np.finfo(float).tiny))
                    low, high = np.log10([low, high])
                points[:, dimension] = (points[:, dimension] - low)/(high - low)
            return points[mask]

        largest_change = 0.
        for index, (before, after) in enumerate(zip(first, last)):
            for trace_before, trace_after in zip(before.data, after.data):
                a = normalized_points(before, trace_before, index)
                b = normalized_points(after, trace_after, index)
                if not len(a) or not len(b):
                    continue
                change = max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max())
                largest_change = max(largest_change, float(change))
        if largest_change < .02:
            raise ValueError(f"Model motion is too small in the published viewport: {name}")
        print(f"Visible numerical model change: {name} passed")


def check_python():
    for name in TUTORIALS:
        page = DOCS / "tutorials" / f"{name}.md"
        text = page.read_text(encoding="utf-8")
        blocks = re.findall(r"(?ms)^```python\s*\n(.*?)^```[ \t]*$", text)
        if not blocks:
            raise ValueError(f"Missing executable Python example in {page.name}")
        if not re.search(r"(?m)^```matlab\s*$", text):
            raise ValueError(f"Missing MATLAB equivalent in {page.name}")
        code = "\n\n".join(blocks)
        environment = {**os.environ, "MPLBACKEND": "Agg", "PYTHONDONTWRITEBYTECODE": "1",
                       "MPLCONFIGDIR": str(ROOT / ".cache" / "matplotlib")}
        result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=environment,
                                capture_output=True, text=True, timeout=120)
        if result.returncode:
            print(f"Python example failed: {page.name}", file=sys.stderr)
            print(result.stdout, file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            return result.returncode
        print(f"Python calculation example: {page.name} passed")
    return 0


def main():
    try:
        check_links()
        check_media()
        check_motion()
        return check_python()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Documentation validation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
