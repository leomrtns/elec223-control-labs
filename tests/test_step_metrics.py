import control as ct
import numpy as np
import pytest

from control_labs.step_metrics import step_metrics


@pytest.mark.parametrize("rate,gain", [(2., 1.), (.2, 3.), (2., -.5)])
def test_first_order_metrics_use_theoretical_final_value(rate, gain):
    system = ct.tf([gain*rate], [1, rate])
    time = np.linspace(0, 12/rate, 12001)
    metrics = step_metrics(system, time)
    assert metrics["status"] == "Asymptotically stable"
    assert metrics["final_value"] == pytest.approx(gain)
    assert metrics["steady_state_error"] == pytest.approx(1 - gain)
    assert metrics["rise_time"] == pytest.approx(np.log(9)/rate, abs=1e-6/rate)
    assert metrics["rise_start"] == pytest.approx(-np.log(.9)/rate, abs=1e-6/rate)
    assert metrics["rise_end"] == pytest.approx(np.log(10)/rate, abs=1e-6/rate)
    assert metrics["settling_time"] == pytest.approx(np.log(50)/rate, abs=1e-6/rate)
    assert metrics["overshoot"] == 0


def test_second_order_overshoot_and_last_band_entry():
    zeta, omega = .2, 2.
    system = ct.tf([omega**2], [1, 2*zeta*omega, omega**2])
    time = np.linspace(0, 30, 30001)
    metrics = step_metrics(system, time)
    assert metrics["overshoot"] == pytest.approx(100*np.exp(-np.pi*zeta/np.sqrt(1-zeta*zeta)), abs=1e-3)
    # The first band entry is before the first peak; settling follows many swings.
    assert metrics["settling_time"] > 8.
    assert metrics["settling_time"] < 11.


def test_short_window_does_not_rename_last_sample_as_final_output():
    time = np.linspace(0, .5, 501)
    output = 1 - np.exp(-time)
    metrics = step_metrics(ct.tf([1], [1, 1]), time, output)
    assert metrics["final_value"] == 1.
    assert metrics["steady_state_error"] == 0.
    assert output[-1] < .4
    assert metrics["rise_time"] is None
    assert metrics["settling_time"] is None
    assert "time window" in metrics["rise_status"]
    assert "time window" in metrics["settling_status"]


def test_delayed_repeated_pole_excursion_is_not_false_settling():
    # G=1+s/(s+1)^2 gives y=1+t*exp(-t). It starts inside 2%,
    # but leaves later: a first band entry at t=0 is not a settling time.
    system = ct.tf([1, 3, 1], [1, 2, 1])
    time = np.linspace(0, .01, 101)
    metrics = step_metrics(system, time)
    assert metrics["settling_time"] is None
    assert "Not confirmed" in metrics["settling_status"]
    assert metrics["overshoot"] < 1.
    assert "later peak" in metrics["overshoot_status"]
    later = step_metrics(system, np.linspace(0, 12, 12001))
    assert later["settling_time"] == pytest.approx(5.64231797, abs=1e-5)
    assert later["overshoot"] == pytest.approx(100/np.e, abs=1e-6)


def test_nonzero_p_error_and_pi_unit_final_value():
    time = np.linspace(0, 30, 3001)
    proportional = step_metrics(ct.tf([300], [1, 10, 320]), time)
    integral = step_metrics(ct.tf([30, 70], [1, 10, 50, 70]), time)
    assert proportional["final_value"] == pytest.approx(300/320)
    assert proportional["steady_state_error"] == pytest.approx(20/320)
    assert integral["final_value"] == pytest.approx(1.)
    assert integral["steady_state_error"] == pytest.approx(0.)


@pytest.mark.parametrize("poles", [[-1., 2.], [-1., 0.], [1j, -1j]])
def test_unstable_or_boundary_internal_poles_suppress_performance_metrics(poles):
    # The visible transfer can look stable even when a hidden mode is not.
    metrics = step_metrics(ct.tf([1], [1, 1]), np.linspace(0, 10, 1001), poles=poles)
    assert metrics["status"] != "Asymptotically stable"
    for key in ["final_value", "rise_time", "settling_time", "overshoot", "steady_state_error"]:
        assert metrics[key] is None
    assert "Undefined" in metrics["rise_status"]


@pytest.mark.parametrize("system", [ct.tf([0], [1]), ct.tf([1, 0], [1, 1])])
def test_zero_dc_gain_has_no_percentage_time_scale(system):
    metrics = step_metrics(system, np.linspace(0, 10, 1001))
    assert metrics["status"] == "Asymptotically stable"
    assert metrics["final_value"] == 0.
    assert metrics["steady_state_error"] == 1.
    assert metrics["rise_time"] is None
    assert metrics["settling_time"] is None
    assert metrics["overshoot"] is None
    assert "final output is zero" in metrics["settling_status"]


def test_constant_gain_has_instantaneous_rise_and_settling():
    metrics = step_metrics(ct.tf([2], [1]), [0., 1.])
    assert metrics["rise_time"] == 0.
    assert metrics["settling_time"] == 0.
    assert metrics["steady_state_error"] == -1.


def test_inverse_response_thresholds_follow_wrong_way_motion():
    from scipy.optimize import brentq
    system = ct.tf([-1, 1], [1, 2, 1])
    time = np.linspace(0, 20, 20001)
    metrics = step_metrics(system, time)
    low = brentq(lambda t: 1 - (1 + 2*t)*np.exp(-t) - .1, 1, 10)
    high = brentq(lambda t: 1 - (1 + 2*t)*np.exp(-t) - .9, 1, 10)
    assert metrics["rise_time"] == pytest.approx(high - low, abs=1e-6)
    assert metrics["settling_time"] > 6.
    assert metrics["overshoot"] == 0.


def test_small_stable_pole_does_not_claim_settling():
    metrics = step_metrics(ct.tf([1e-8], [1, 1e-8]), np.linspace(0, 100, 101))
    assert metrics["status"] == "Asymptotically stable"
    assert metrics["final_value"] == 1.
    assert metrics["rise_time"] is None
    assert metrics["settling_time"] is None


def test_reference_amplitude_is_used_by_simulation_and_error():
    metrics = step_metrics(ct.tf([1], [1, 1]), np.linspace(0, 10, 1001), reference=2.)
    assert metrics["final_value"] == 2.
    assert metrics["steady_state_error"] == 0.
    assert metrics["rise_time"] == pytest.approx(np.log(9), abs=1e-4)


@pytest.mark.parametrize("time", [[1., 2.], [0., 0.], [0., np.nan], [0.]])
def test_invalid_time_grid_is_rejected(time):
    with pytest.raises(ValueError, match="[Tt]ime"):
        step_metrics(ct.tf([1], [1, 1]), time)


def test_mismatched_output_and_unsupported_models_are_rejected():
    with pytest.raises(ValueError, match="Output"):
        step_metrics(ct.tf([1], [1, 1]), [0., 1.], [0., 1., 2.])
    with pytest.raises(ValueError, match="proper"):
        step_metrics(ct.tf([1, 0], [1]), [0., 1.])
    with pytest.raises(ValueError, match="continuous"):
        step_metrics(ct.tf([1], [1, -.5], .1), [0., .1])
