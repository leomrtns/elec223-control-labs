import control as ct
import numpy as np
import pytest

from control_labs.teaching import (LOCUS_EXAMPLES, alias_frequency, characteristic_roots,
                                   controller, crossover_gain, discrete_pole, second_order, stability_label)


def test_lecture_root_locus_crossing():
    system = LOCUS_EXAMPLES[3].system()
    for gain, label in [(0, "On stability boundary"), (3, "Asymptotically stable"),
                        (6, "On stability boundary"), (7, "Unstable")]:
        assert stability_label(characteristic_roots(system, gain)) == label
    np.testing.assert_allclose(np.sort_complex(characteristic_roots(system, 6)),
                               np.sort_complex([-3, 1j*np.sqrt(2), -1j*np.sqrt(2)]), atol=1e-7)


def test_breakaway_has_repeated_pole():
    np.testing.assert_allclose(characteristic_roots(LOCUS_EXAMPLES[1].system(), 1), [-1, -1])


def test_pi_worked_example():
    plant, shape = ct.tf([1], [1, 1]), controller("PI", zero=0.2)
    gain = crossover_gain(plant, shape, 2)
    assert gain == pytest.approx(2.22497, rel=1e-5)
    assert abs(ct.evalfr(gain*shape*plant, 2j)) == pytest.approx(1)
    assert ct.margin(gain*shape*plant)[1] == pytest.approx(110.8545, abs=1e-3)
    assert ct.dcgain(ct.feedback(gain*shape*plant)) == pytest.approx(1)


def test_lead_and_lag_conventions():
    alpha = 1/3
    lead = controller("Lead", 4*np.sqrt(alpha), 4/np.sqrt(alpha))
    assert ct.dcgain(lead) == pytest.approx(1)
    assert abs(ct.evalfr(lead, 4j)) == pytest.approx(np.sqrt(3))
    assert np.angle(ct.evalfr(lead, 4j), deg=True) == pytest.approx(30)
    lag = controller("Lag", 0.2, 0.02)
    assert ct.dcgain(lag) == pytest.approx(10)
    assert np.angle(ct.evalfr(lag, 2j), deg=True) == pytest.approx(-5.13765, abs=1e-4)


def test_second_order_peak_matches_lecture():
    zeta, omega = 0.4, 2
    response = ct.step_response(second_order(zeta, omega), np.linspace(0, 15, 10000))
    assert max(response.outputs)-1 == pytest.approx(np.exp(-np.pi*zeta/np.sqrt(1-zeta*zeta)), abs=1e-5)


@pytest.mark.parametrize("frequency,rate", [(70, 100), (200, 10), (50, 100), (0, 100), (137, 80)])
def test_alias_has_identical_cosine_samples(frequency, rate):
    alias = alias_frequency(frequency, rate)
    time = np.arange(100)/rate
    assert 0 <= alias <= rate/2
    np.testing.assert_allclose(np.cos(2*np.pi*frequency*time), np.cos(2*np.pi*alias*time), atol=1e-11)


def test_numerical_discretisation_can_destabilise():
    assert abs(discrete_pole(-1, 3, "Forward Euler")) > 1
    for method in ["Exact", "Backward Euler", "Trapezoidal"]:
        assert abs(discrete_pole(-1, 3, method)) < 1
    assert abs(discrete_pole(-1, 2, "Forward Euler")) == 1


def test_repeated_imaginary_poles_are_unstable():
    assert stability_label(np.array([1j, 1j, -1j, -1j])).startswith("Unstable")


def test_unstable_response_window_stays_finite():
    from control_labs.lecture_plots import response_plot
    # The requested interval would overflow exp(20t).
    figure = response_plot([("Unstable", ct.tf([1], [1, -20]))], horizon=80)
    assert np.isfinite(figure.data[0].y).all()
    assert max(figure.data[0].x) == pytest.approx(1.)


def test_unstable_sampled_window_retains_actual_mode_values():
    from control_labs.lecture_plots import sampled_mode_plot
    methods = ["Exact", "Forward Euler", "Backward Euler", "Trapezoidal"]
    poles = np.array([discrete_pole(-1., 3., method) for method in methods])
    figure = sampled_mode_plot(poles, 3., methods)
    # (-2)^4=16 remains visible; the next actual value -32 is outside this window.
    np.testing.assert_array_equal(figure.data[1].y, [1., -2., 4., -8., 16.])
    np.testing.assert_array_equal(figure.data[1].x, [0., 3., 6., 9., 12.])
    for pole, trace in zip(poles, figure.data):
        np.testing.assert_allclose(trace.y, pole**np.arange(5))
        assert np.isfinite(trace.y).all()
    assert any("first 5 of 21" in annotation.text for annotation in figure.layout.annotations)


def test_stable_sampled_window_keeps_all_samples():
    from control_labs.lecture_plots import sampled_mode_plot
    figure = sampled_mode_plot([0.5, -1.], .1, ["Decay", "Boundary"])
    assert len(figure.data[0].x) == 21
    np.testing.assert_array_equal(figure.data[1].y, (-1.)**np.arange(21))
    assert not figure.layout.annotations
