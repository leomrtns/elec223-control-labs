from pathlib import Path

import numpy as np
from scipy.linalg import expm
from streamlit.testing.v1 import AppTest

from control_labs.observer import A, B, C, observer_gains, observer_response


def test_observer_gains_reproduce_lecture_pole_placement():
    k, l = observer_gains()
    np.testing.assert_allclose(k, [[18., 6.]])
    np.testing.assert_allclose(l, [[10.], [10.]])
    np.testing.assert_allclose(np.sort(np.linalg.eigvals(A - B @ k)), [-5., -4.])
    np.testing.assert_allclose(np.sort(np.linalg.eigvals(A - l @ C)), [-7., -6.])


def test_observer_feedback_uses_estimate_and_measured_position():
    params = dict(controller_rate=3., observer_rate=5., initial_position=.75, initial_velocity=-.4, horizon=2.)
    time, state, estimate, k, l = observer_response(params)
    initial = [params["initial_position"], params["initial_velocity"], 0., 0.]
    np.testing.assert_allclose(state[0], initial[:2])
    np.testing.assert_allclose(estimate[0], [0., 0.])

    # Form the equations in [x, x̂] coordinates directly from u = -Kx̂ and y = Cx.
    bk, lc = B @ k, l @ C
    direct = np.block([[A, -bk], [lc, A - bk - lc]])
    for index in (1, 100, 500):
        expect = expm(direct * time[index]) @ initial
        np.testing.assert_allclose(state[index], expect[:2], atol=1e-11)
        np.testing.assert_allclose(estimate[index], expect[2:], atol=1e-11)


def test_observer_app_controls_render_the_recordable_activity():
    path = Path(__file__).resolve().parents[1] / "observer_app.py"
    app = AppTest.from_file(str(path), default_timeout=15).run()
    assert not app.exception
    assert len(app.get("plotly_chart")) == 2
    app.sidebar.slider(key="observer_rate").set_value(2.).run()
    assert not app.exception
    app.sidebar.radio(key="recording_mode").set_value("Record GIF").run()
    assert not app.exception
    assert app.sidebar.button(key="capture_initial_observer").label == "Capture initial state"
