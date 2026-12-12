# Poles and time response

[Tutorial home and interactive workflow](../README.md)

## Summary and place in the course

Lectures 5–7 connect pole locations with the shape of a response. This activity
puts the pole diagram beside the step or impulse response so that a prediction
about decay or oscillation can be checked immediately.

The main experiment compares two second-order systems. Holding natural
frequency, damping ratio, or real part fixed isolates a different relationship.
It supports the lecture discussions of overshoot, peak time, settling time,
and the distinction between stability and a response that has settled within
the displayed time window.

## Equations and parameter meanings

The second-order model has no zeros and unity DC gain:

$$
G(s)=\frac{\omega_n^2}{s^2+2\zeta\omega_n s+\omega_n^2}.
$$

For $0\leq\zeta<1$, its poles are

$$
p_{1,2}=-\zeta\omega_n\pm j\omega_n\sqrt{1-\zeta^2}.
$$

| Parameter | Meaning | Unit |
|---|---|---|
| $\zeta$ | Damping ratio | Dimensionless |
| $\omega_n$ | Undamped natural angular frequency | rad s$^{-1}$ |
| $\sigma=\zeta\omega_n$ | Exponential decay rate for underdamped poles | s$^{-1}$ |
| $\omega_d=\omega_n\sqrt{1-\zeta^2}$ | Damped oscillation frequency | rad s$^{-1}$ |

For a unit step from rest, with $0<\zeta<1$,

$$
\%OS=100e^{-\pi\zeta/\sqrt{1-\zeta^2}},\qquad
t_p=\frac{\pi}{\omega_n\sqrt{1-\zeta^2}},\qquad
t_s\approx\frac{4}{\zeta\omega_n}.
$$

The settling-time expression approximates the 2% criterion for the underdamped
model. At $\zeta=0$ oscillations persist. At $\zeta=1$ the poles coincide;
above 1 they separate along the negative real axis. The peak-time formula
applies over $0<\zeta<1$, where the response has an oscillatory first peak.

The optional first-order model is $G(s)=1/(s+a)$. Its pole is $-a$;
for $a>0$, $\tau=1/a$ and the unit-step final output is $1/a$.
The lecture's normalised form $a/(s+a)$ has the same time constant and final
output 1. Here the numerator remains 1, so changing $a$ changes both decay
rate and DC gain. At $a=0$ a step produces a ramp; $a<0$ gives growth.

## Engineering method and interpretation

Specify acceptable overshoot, settling time, and oscillation frequency before
comparing responses. A controlled parameter comparison then identifies the
effect of each design change and the resulting tradeoffs.

| Quantity | Static comparison | Animated sweep |
|---|---|---|
| Model and input | Second order; unit step from rest | Same |
| Natural frequency $\omega_n$ | 2 rad s$^{-1}$ for both systems | Fixed at 2 rad s$^{-1}$ |
| Damping ratio $\zeta$ | 0.4 compared with 0.8 | 0.1 to 1.2; one varying system |
| Response time window | 12 s | Fixed at 12 s |
| Animation playback | — | 8 s, looping |

At fixed $\omega_n$, increasing $\zeta$ from 0.4 to 0.8 reduces overshoot
from approximately 25.38% to 1.52%. The first-peak time increases from
1.714 s to 2.618 s, while the approximate 2% settling time decreases from
5 s to 2.5 s. Each measure describes a different aspect of transient
performance and should be assessed against its own requirement.

![Second-order pole and step-response comparison at natural frequency 2 rad/s](../assets/poles.png)

The static figure links that overshoot/settling tradeoff with the pole
locations. The shaded band marks output 0.98–1.02. It helps judge settling
only when the response subsequently remains inside the band.

![Damping ratio changes from 0.1 to 1.2 with natural frequency fixed at 2 rad/s](../assets/poles.gif)

The eight-second loop passes through underdamping, critical damping, and
overdamping. Below critical damping the poles move around a circle of radius
$\omega_n$; beyond it they split along the real axis. For $\zeta>1$ the
dominant real pole moves towards the origin and its decay becomes slower.
Specifying both overshoot and settling time captures this tradeoff.

The common 12 s axis makes the change visible without resizing each frame.
At $\zeta=0.1$, the approximate 2% settling time is 20 s, so its early frames
show an incompletely settled response. A settling-time assessment requires a
longer analysis interval in this case. Each frame represents a separate
system's response over the labelled 12 s; the full parameter sweep plays in 8 s.

Two additional controlled comparisons distinguish the underlying effects.
At fixed $\zeta$, increasing $\omega_n$ scales response time without changing
percentage overshoot. At fixed $\zeta\omega_n$, underdamped systems have the
same exponential decay rate and can have different oscillation and peak
times. These comparisons help identify which performance measures change
under a proposed design adjustment.

## Reproduce the calculation in Python

Run from the repository root with the installed project dependencies. The
script uses the same `second_order` model as the app and saves a labelled
figure under `.cache/tutorials`. For a headless check, set `MPLBACKEND=Agg`.

```python
from pathlib import Path

import control as ct
import matplotlib.pyplot as plt
import numpy as np

from control_labs.teaching import second_order

omega_n = 2.0
zetas = (0.4, 0.8)
time = np.linspace(0.0, 12.0, 2401)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

for zeta in zetas:
    system = second_order(zeta, omega_n)
    expected = np.array([
        -zeta * omega_n + 1j * omega_n * np.sqrt(1.0 - zeta**2),
        -zeta * omega_n - 1j * omega_n * np.sqrt(1.0 - zeta**2),
    ])
    poles = ct.poles(system)
    np.testing.assert_allclose(np.sort_complex(poles),
                               np.sort_complex(expected))
    assert np.isclose(ct.dcgain(system), 1.0)
    response = ct.step_response(system, time)
    overshoot = 100.0 * np.exp(-np.pi * zeta / np.sqrt(1.0 - zeta**2))
    peak_time = np.pi / (omega_n * np.sqrt(1.0 - zeta**2))
    numerical_overshoot = 100.0 * (np.max(response.outputs) - 1.0)
    assert np.isclose(numerical_overshoot, overshoot, atol=0.01)
    print(f"zeta={zeta}: OS={overshoot:.3f}%, tp={peak_time:.4f} s")
    label = f"zeta={zeta}, omega_n={omega_n} rad/s"
    axes[0].plot(poles.real, poles.imag, "x", ms=10, label=label)
    axes[1].plot(response.time, response.outputs, label=label)

# Check the app's first-order convention as a separate calculation.
a = 2.0
first_order = ct.tf([1.0], [1.0, a])
assert np.isclose(ct.dcgain(first_order), 1.0 / a)
assert np.isclose(-ct.poles(first_order)[0].real, a)
print(f"First order: time constant={1/a:g} s, final output={1/a:g}")

axes[0].axhline(0.0, color="0.7", lw=0.8)
axes[0].axvline(0.0, color="0.7", lw=0.8)
axes[0].set(xlabel="Real part (1/s)", ylabel="Imaginary part (rad/s)",
            title="Second-order poles")
axes[0].set_aspect("equal", adjustable="datalim")
axes[1].axhspan(0.98, 1.02, color="green", alpha=0.12)
axes[1].axhline(1.0, color="0.5", ls=":")
axes[1].set(xlabel="Time (s)", ylabel="Output", title="Unit-step response")
for ax in axes:
    ax.grid(True)
    ax.legend(fontsize=8)
fig.tight_layout()
output = Path(".cache/tutorials")
output.mkdir(parents=True, exist_ok=True)
fig.savefig(output / "poles-python.png", dpi=150)
plt.show()
```

## Equivalent calculation in MATLAB

This example requires MATLAB Control System Toolbox and uses the same
transfer functions and parameters. MATLAB execution remains unverified in
the Python development environment.

```matlab
clear; close all;
s = tf('s');
wn = 2;
zetas = [0.4, 0.8];
t = linspace(0, 12, 2401);
figure;
tiledlayout(1, 2);
ax1 = nexttile; hold(ax1, 'on');
ax2 = nexttile; hold(ax2, 'on');
for zeta = zetas
    G = wn^2 / (s^2 + 2*zeta*wn*s + wn^2);
    p = pole(G);
    [y, time] = step(G, t);
    os = 100 * exp(-pi*zeta / sqrt(1-zeta^2));
    tp = pi / (wn * sqrt(1-zeta^2));
    assert(abs(dcgain(G)-1) < 1e-10);
    assert(abs(100*(max(y)-1)-os) < 0.01);
    fprintf('zeta=%.1f: OS=%.3f%%, tp=%.4f s\n', zeta, os, tp);
    label = sprintf('zeta=%.1f, wn=%.1f rad/s', zeta, wn);
    plot(ax1, real(p), imag(p), 'x', 'MarkerSize', 10, ...
         'DisplayName', label);
    plot(ax2, time, y, 'DisplayName', label);
end
xlabel(ax1, 'Real part (1/s)'); ylabel(ax1, 'Imaginary part (rad/s)');
title(ax1, 'Second-order poles'); axis(ax1, 'equal');
xlabel(ax2, 'Time (s)'); ylabel(ax2, 'Output');
title(ax2, 'Unit-step response');
yline(ax2, 1, ':', 'Final value');
yline(ax2, 0.98, '--'); yline(ax2, 1.02, '--');
grid(ax1, 'on'); grid(ax2, 'on');
legend(ax1, 'show'); legend(ax2, 'show');
a = 2;
Gfirst = 1 / (s+a);
assert(abs(dcgain(Gfirst)-1/a) < 1e-10);
fprintf('First order: tau=%.3f s, final output=%.3f\n', 1/a, 1/a);
```

## Questions to take back to the lectures

- Why does increasing $\omega_n$ at fixed $\zeta$ preserve percentage overshoot?
- How can two systems have the same exponential decay and different peak times?
- Why is a first-order response's final value sensitive to whether the
  numerator is 1 or $a$?

Compare your answers with the parameter-variation figure in Lecture 5 and
the overshoot and settling-time expressions in Lecture 6.
