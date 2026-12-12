"""Check tutorial links, published media, and executable Python examples.

Run with the development environment from any directory. MATLAB examples are
reviewed documentation; this checker does not claim to execute MATLAB.
"""

from pathlib import Path
import os
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ACTIVITIES = ("pid", "poles", "root-locus", "bode", "compensation", "sampling", "state-space")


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
    for name in ACTIVITIES:
        for extension in ("png", "gif"):
            path = DOCS / "assets" / f"{name}.{extension}"
            with Image.open(path) as image:
                if image.size != (1280, 720):
                    raise ValueError(f"Unexpected figure size: {path.name}: {image.size}")
                if extension == "gif":
                    if image.n_frames != 30 or image.info.get("loop") != 0:
                        raise ValueError(f"Unexpected animation frames or loop setting: {path.name}")
                    milliseconds = 0
                    for frame in range(image.n_frames):
                        image.seek(frame)
                        image.load()
                        milliseconds += image.info["duration"]
                    if milliseconds != 3000:
                        raise ValueError(f"Unexpected animation playback duration: {path.name}")
                else:
                    image.verify()
    print("Published media: 7 PNGs and 7 looping, three-second GIFs passed")


def check_python():
    for name in ACTIVITIES:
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
        return check_python()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Documentation validation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
