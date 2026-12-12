"""Conservative continuous-time step metrics relative to the theoretical final value.

Rise, settling and peak values are estimates from the displayed samples, not from
the last sample treated as a final value. A transient envelope additionally
checks that a reported settling time is not followed by an unobserved excursion.
"""

import math

import control as ct
import numpy as np
from scipy.signal import residue

from .teaching import stability_label


def _first_crossing(time, normalized, level):
    reached = np.flatnonzero(normalized >= level)
    if not len(reached):
        return None
    index = int(reached[0])
    if index == 0:
        return float(time[0])
    previous, current = normalized[index - 1:index + 1]
    fraction = (level - previous)/(current - previous)
    return float(time[index - 1] + fraction*(time[index] - time[index - 1]))


def _remaining_transient_bound(system, final_value, reference, horizon):
    """Bound |y(t)-y∞| for all t>=horizon, including repeated-pole terms.

    For a term r/(s-p)^j the time response is r*t^(j-1)*exp(p*t)/(j-1)!.
    Its absolute maximum after the horizon occurs at that horizon or at
    t=(j-1)/(-Re(p)). The sum of these maxima is conservative. Near-coincident
    poles or numerical errors may make the bound loose; they must never cause
    an unsupported claim that the response has settled.
    """
    numerator = np.asarray(system.num[0][0], dtype=float)*reference
    denominator = np.asarray(system.den[0][0], dtype=float)
    difference = np.polysub(numerator, final_value*denominator)
    # N(s)-G(0)D(s) has an exact zero at the origin. Cancel that factor
    # analytically from the step's extra 1/s before finding transient residues.
    if not np.isclose(difference[-1], 0., rtol=0., atol=1e-10*max(1., abs(final_value))):
        return math.inf
    transient_numerator = np.trim_zeros(difference[:-1], "f")
    if not len(transient_numerator):
        return 0.
    try:
        coefficients, poles, direct = residue(transient_numerator, denominator, tol=1e-8)
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        return math.inf
    if len(direct) or not np.isfinite(coefficients).all() or not np.isfinite(poles).all():
        return math.inf
    bound = 0.
    power = 0
    previous = None
    for coefficient, pole in zip(coefficients, poles):
        power = power + 1 if previous is not None and abs(pole - previous) < 1e-8 else 0
        previous = pole
        if pole.real >= 0:
            return math.inf
        if coefficient == 0:
            continue
        peak_time = max(float(horizon), power/(-float(pole.real)))
        logarithm = math.log(abs(coefficient)) - math.lgamma(power + 1) + float(pole.real)*peak_time
        if power:
            logarithm += power*math.log(peak_time)
        try:
            bound += math.exp(logarithm)
        except OverflowError:
            return math.inf
    # A small upward rounding allowance avoids certification exactly at a band
    # edge because of floating-point roundoff in a modal decomposition.
    return bound*(1 + 1e-9)


def step_metrics(system, time, output=None, *, poles=None, reference=1.0):
    """Return step-performance values and explanatory status strings.

    The input steps from zero to ``reference`` at t=0 with zero initial state.
    If ``output`` is supplied it must represent that same experiment on ``time``.
    Rise time is the first 10%-to-90% interval relative to the theoretical final
    output (signed normalization also supports negative gains). Settling is the
    final observed entry into a ±2% band about that final output, confirmed by a
    conservative model tail bound. Overshoot is the observed peak percentage;
    its status explicitly identifies a value still limited by the time window.

    Supply complete internal ``poles`` when a transfer function hides modes.
    No finite performance values are returned for unstable or boundary modes.
    A small absolute 1e-10 pole tolerance treats numerically ambiguous modes as
    boundary modes; it does not mistake an ordinary slow pole such as -1e-8 for
    a settled response. Only proper, continuous-time SISO models are supported.
    """
    time = np.asarray(time, dtype=float)
    if time.ndim != 1 or len(time) < 2 or not np.isfinite(time).all():
        raise ValueError("Time must contain at least two finite samples.")
    if abs(time[0]) > 1e-12 or np.any(np.diff(time) <= 0):
        raise ValueError("The step time grid must start at zero and increase strictly.")
    if not math.isfinite(reference):
        raise ValueError("The reference step must be finite.")
    system = ct.tf(system)
    if system.ninputs != 1 or system.noutputs != 1 or not ct.isctime(system):
        raise ValueError("Step metrics require a continuous-time SISO model.")
    if len(system.num[0][0]) > len(system.den[0][0]):
        raise ValueError("Step metrics require a proper transfer function.")
    internal_poles = np.asarray(ct.poles(system) if poles is None else poles, dtype=complex)
    if internal_poles.ndim != 1 or not np.isfinite(internal_poles).all():
        raise ValueError("Internal poles must be a finite one-dimensional sequence.")
    status = stability_label(internal_poles, tolerance=1e-10)
    result = dict(status=status, final_value=None, rise_time=None, rise_start=None, rise_end=None, settling_time=None,
                  overshoot=None, steady_state_error=None, rise_status="Undefined",
                  settling_status="Undefined", overshoot_status="Undefined")
    if status != "Asymptotically stable":
        reason = "Undefined: the internal model is not asymptotically stable."
        result.update(rise_status=reason, settling_status=reason, overshoot_status=reason)
        return result
    theoretical = complex(ct.dcgain(system))*reference
    if not (math.isfinite(theoretical.real) and math.isfinite(theoretical.imag)) or abs(theoretical.imag) > 1e-10:
        reason = "Undefined: the theoretical final output is not finite and real."
        result.update(rise_status=reason, settling_status=reason, overshoot_status=reason)
        return result
    final = float(theoretical.real)
    result.update(final_value=final, steady_state_error=float(reference - final))
    if final == 0:
        reason = "Undefined: the final output is zero, so percentage normalization has no scale."
        result.update(rise_status=reason, settling_status=reason, overshoot_status=reason)
        return result
    if output is None:
        if len(system.den[0][0]) == 1:
            output = np.full_like(time, final)
        else:
            output = np.asarray(ct.step_response(system, time).outputs).squeeze()*reference
    output = np.asarray(output, dtype=float).squeeze()
    if output.ndim != 1 or output.shape != time.shape or not np.isfinite(output).all():
        raise ValueError("Output must contain one finite value for every time sample.")
    normalized = output/final
    if not np.isfinite(normalized).all():
        reason = "Undefined: the normalized response exceeds numerical range."
        result.update(rise_status=reason, settling_status=reason, overshoot_status=reason)
        return result
    low, high = (_first_crossing(time, normalized, threshold) for threshold in (.1, .9))
    result.update(rise_start=low, rise_end=high)
    if low is not None and high is not None:
        result.update(rise_time=max(0., high - low), rise_status="Observed 10–90% rise within time window.")
    else:
        result["rise_status"] = "Not observed within time window: the response has not reached 90% of its theoretical final output."
    peak = float(np.max(normalized))
    overshoot = max(0., 100*(peak - 1))
    result["overshoot"] = overshoot
    tail = _remaining_transient_bound(system, final, reference, time[-1])
    if peak > 1 and tail <= (peak - 1)*abs(final):
        result["overshoot_status"] = "Observed peak within time window; remaining model transient is smaller."
    elif peak <= 1:
        result["overshoot_status"] = "No overshoot observed within time window."
    else:
        result["overshoot_status"] = "Observed overshoot within time window; a later peak is not yet excluded."
    within_band = np.abs(normalized - 1) <= .02
    if not within_band[-1]:
        result["settling_status"] = "Not observed within time window: the final sample is outside the 2% band."
    elif tail > .02*abs(final):
        result["settling_status"] = "Not confirmed within time window: a later 2% band excursion is not yet excluded."
    else:
        outside = np.flatnonzero(~within_band)
        if not len(outside):
            settling = 0.
        else:
            last = int(outside[-1])
            first_error, next_error = normalized[last:last + 2] - 1
            boundary = math.copysign(.02, first_error)
            fraction = (boundary - first_error)/(next_error - first_error)
            settling = time[last] + fraction*(time[last + 1] - time[last])
        result.update(settling_time=float(settling), settling_status="Final 2% band entry observed; remaining model transient is inside the band.")
    return result
