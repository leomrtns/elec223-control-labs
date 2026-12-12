"""Exercise the actual snapshot buttons and downloadable GIF through Streamlit."""

from io import BytesIO
from pathlib import Path

from PIL import Image
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).parents[1]


def test_capture_export_and_invalidate_old_download():
    app = AppTest.from_file(str(ROOT / "lecture_app.py"), default_timeout=90).run()
    app.radio(key="recording_mode").set_value("Record GIF").run()
    app.button(key="capture_initial_poles").click().run()
    app.slider(key="poles_zeta").set_value(0.8).run()
    app.button(key="capture_final_poles").click().run()
    assert app.slider(key="gif_duration_poles").value == 8.0
    app.slider(key="gif_duration_poles").set_value(3.0).run()
    app.button(key="create_gif_poles").click().run(timeout=90)
    assert not app.exception, [e.value for e in app.exception]
    snapshots = app.session_state["recording_snapshots_poles"]
    assert snapshots["initial"]["zeta"] == 0.4
    assert snapshots["final"]["zeta"] == 0.8
    duration, data = snapshots["gif"]
    assert duration == 3.0
    with Image.open(BytesIO(data)) as gif:
        assert 2 <= gif.n_frames <= 15
        assert gif.size == (1280, 720)
        assert gif.info["duration"] >= 800
        elapsed = 0
        for i in range(gif.n_frames):
            gif.seek(i)
            elapsed += gif.info["duration"]
        assert elapsed == 3000
        assert gif.info["duration"] >= 800
    assert len(app.get("download_button")) == 1
    app.button(key="capture_final_poles").click().run()
    assert "gif" not in app.session_state["recording_snapshots_poles"]
    assert not app.get("download_button")


def test_categorical_changes_explain_why_capture_cannot_animate():
    app = AppTest.from_file(str(ROOT / "lecture_app.py"), default_timeout=30).run()
    app.radio(key="recording_mode").set_value("Record GIF").run()
    app.button(key="capture_initial_poles").click().run()
    app.selectbox(key="poles_family").set_value("First order").run()
    app.button(key="capture_final_poles").click().run()
    app.button(key="create_gif_poles").click().run()
    assert not app.exception
    assert any("same model" in message.value.lower() for message in app.warning)
    assert not app.get("download_button")


def test_fixed_reference_alias_sweep_exports_fifteen_seconds_with_matching_pauses():
    app = AppTest.from_file(str(ROOT / "lecture_app.py"), default_timeout=90).run()
    app.radio(key="activity").set_value("Analogue to digital").run()
    app.button(key="ad_prepare_sweep").click().run()
    assert app.slider(key="gif_duration_analogue_digital").value == 15.
    app.button(key="create_gif_analogue_digital").click().run(timeout=90)
    assert not app.exception, [e.value for e in app.exception]
    snapshots = app.session_state["recording_snapshots_analogue_digital"]
    assert snapshots["initial"]["reference_frequency"] == snapshots["final"]["reference_frequency"] == 70.
    duration, data = snapshots["gif"]
    assert duration == 15.
    with Image.open(BytesIO(data)) as gif:
        durations = []
        for index in range(gif.n_frames):
            gif.seek(index)
            durations.append(gif.info["duration"])
        assert sum(durations) == 15000
        assert gif.n_frames == 55
        assert sum(value >= 1000 for value in durations) == 5  # Endpoints and 30, 70, 130 Hz.
    assert len(app.get("download_button")) == 1
