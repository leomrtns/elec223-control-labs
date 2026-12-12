import numpy as np
import pytest

from control_labs.state_space import (rank_tests, state_space_model, state_space_response,
                                      state_space_scene)


def hidden_params(**updates):
    params = dict(model="Hidden mode", hidden_rate=2., input_coupling=0., output_coupling=0.,
                  x1_initial=1., x2_initial=1., force=0., horizon=4.)
    params.update(updates)
    return params


def test_hidden_unstable_state_is_absent_from_output():
    params = hidden_params()
    time, output, states = state_space_response(params)
    np.testing.assert_allclose(output, np.exp(-time), rtol=1e-10)
    np.testing.assert_allclose(states[:, 1], np.exp(2*time), rtol=1e-10)
    assert states[-1, 1] > 1000
    assert output[-1] < 0.02


def test_couplings_change_rank_for_distinct_modes():
    for coupling, expected in [(0., 1), (1., 2)]:
        a, b, c, _ = state_space_model(hidden_params(input_coupling=coupling, output_coupling=coupling))
        controllability, observability = rank_tests(a, b, c)
        assert np.linalg.matrix_rank(controllability) == expected
        assert np.linalg.matrix_rank(observability) == expected


def test_repeated_modes_need_separate_input_output_directions():
    a, b, c, _ = state_space_model(hidden_params(hidden_rate=-1., input_coupling=1., output_coupling=1.))
    controllability, observability = rank_tests(a, b, c)
    assert np.linalg.matrix_rank(controllability) == 1
    assert np.linalg.matrix_rank(observability) == 1


def test_mass_spring_damper_lecture_matrices_and_initial_state():
    params = dict(model="Mass–spring–damper", mass=1., damping=10., stiffness=20.,
                  x1_initial=0.5, x2_initial=-0.2, force=1., horizon=10.)
    a, b, c, d = state_space_model(params)
    np.testing.assert_allclose(a, [[0, 1], [-20, -10]])
    np.testing.assert_allclose(b, [[0], [1]])
    np.testing.assert_allclose(c, [[1, 0]])
    assert d.item() == 0
    time, output, states = state_space_response(params)
    np.testing.assert_allclose(states[0], [0.5, -0.2])
    assert output[-1] == pytest.approx(0.05, abs=1e-8)
    np.testing.assert_allclose(output, states[:, 0])


def test_hidden_integrator_handles_zero_eigenvalue():
    time, _, states = state_space_response(hidden_params(hidden_rate=0., input_coupling=1., force=2.))
    np.testing.assert_allclose(states[:, 1], 1 + 2*time, rtol=1e-12)


def test_scene_keeps_internal_states_and_labels_in_recorded_figures():
    figures = state_space_scene(hidden_params())
    assert len(figures) == 2
    assert "λ₂=2" in figures[1].layout.title.text
    assert "x₂(0)=1" in figures[1].layout.title.text
    assert figures[1].layout.xaxis2.title.text == "Time (s)"
    assert len(figures[1].data) == 3
    assert all(np.isfinite(trace.y).all() for figure in figures for trace in figure.data)
