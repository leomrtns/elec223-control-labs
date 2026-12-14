from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from control_labs.sampled_feedback import (LECTURE_INTERVAL, sampled_feedback_response,
                                           sampled_feedback_scene)


@pytest.mark.parametrize("gain,pole", [(2., 0.), (6., -1.), (8., -1.5)])
def test_exact_held_feedback_reproduces_the_lecture_poles_and_samples(gain, pole):
    model = sampled_feedback_response(gain, LECTURE_INTERVAL)
    assert model.poles == pytest.approx([pole])
    np.testing.assert_allclose(model.samples, pole**np.arange(model.samples.size), atol=1e-12)
    np.testing.assert_allclose(model.commands, -gain * model.samples[:-1])
    np.testing.assert_allclose(model.continuous, np.exp(-(2 + gain) * model.time))


def test_held_response_solves_the_plant_between_samples():
    model = sampled_feedback_response(8., LECTURE_INTERVAL)
    halfway = LECTURE_INTERVAL / 2
    index = np.searchsorted(model.time, halfway)
    assert model.time[index] == pytest.approx(halfway)
    assert model.held[index] == pytest.approx(5/np.sqrt(2) - 4)
    assert np.all(np.diff(model.time) > 0.)
    np.testing.assert_allclose(model.held[np.searchsorted(model.time, model.sample_times)], model.samples)


def test_one_tick_delay_can_destabilise_the_exact_held_loop():
    immediate = sampled_feedback_response(12., .1)
    delayed = sampled_feedback_response(12., .1, delay=True)
    assert immediate.poles == pytest.approx([-.2688847285])
    assert np.abs(delayed.poles) == pytest.approx([1.04288805, 1.04288805])
    np.testing.assert_allclose(delayed.commands, np.r_[0., -12 * delayed.samples[:-2]])
    assert delayed.samples[1] == pytest.approx(np.exp(-.2))
    assert delayed.samples[2] == pytest.approx(np.exp(-.4) - 6 * (1 - np.exp(-.2)))


def test_scene_displays_actual_poles_and_samples():
    params = dict(gain=8., interval=LECTURE_INTERVAL, delay=False)
    pole_plot, response = sampled_feedback_scene(params)
    assert "Unstable" in pole_plot.layout.title.text
    pole_trace = next(trace for trace in pole_plot.data if trace.name == "Poles")
    assert pole_trace.x == pytest.approx([-1.5])
    assert pole_trace.y == pytest.approx([0.])
    assert response.layout.xaxis.title.text == "Time (s)"
    sample_trace = next(trace for trace in response.data if trace.name == "Sampled output")
    assert sample_trace.y == pytest.approx([1., -1.5, 2.25, -3.375, 5.0625, -7.59375])


def test_standalone_sampled_feedback_can_compare_computation_delays():
    path = Path(__file__).parents[1] / "sampled_feedback_app.py"
    app = AppTest.from_file(str(path)).run()
    assert not app.exception, [error.value for error in app.exception]
    app.slider(key="sampled_feedback_gain").set_value(12.)
    app.number_input(key="sampled_feedback_interval").set_value(.1)
    app.toggle(key="sampled_feedback_delay").set_value(True).run()
    assert not app.exception, [error.value for error in app.exception]
    assert any("z^2-az+bK" in equation.value for equation in app.latex)
