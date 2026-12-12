# Poles and time response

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

For an underdamped system, $0\leq\zeta<1$, its poles are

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

The settling-time expression is a 2% approximation for the underdamped model;
it is not a formula for every system. At $\zeta=0$ oscillations do not decay.
At $\zeta=1$ the poles coincide; above 1 they separate along the negative real
axis. Do not extend the underdamped peak-time formula into these regimes.

The optional first-order model is $G(s)=1/(s+a)$. Its pole is $-a$;
for $a>0$, $\tau=1/a$ and the unit-step final output is $1/a$.
The lecture's normalised form $a/(s+a)$ has the same time constant but final
output 1. The app keeps the numerator at 1, so changing $a$ changes both decay
rate and DC gain. At $a=0$ a step produces a ramp; $a<0$ gives growth.

## Expected usage

1. Choose **Poles and time response**, **Second order**, and **Step**.
2. Select **Same natural frequency**, with $\omega_n=2$ rad s$^{-1}$,
   $\zeta=0.4$, comparison $\zeta=0.8$, and a 12 s time window.
3. Predict which curve has greater overshoot before revealing the interpretation.
   The expected overshoots are approximately 25.38% and 1.52%.
4. Notice that the more damped response has a later first peak:
   approximately 2.618 s rather than 1.714 s. Less overshoot does not mean an
   earlier first peak at fixed $\omega_n$.
5. Change to **Same damping ratio** and increase comparison $\omega_n$.
   The response becomes faster while percentage overshoot stays the same.
6. Try **Same real part**. Both underdamped pole pairs have the same
   exponential decay rate; their oscillation frequencies can still differ.

![Second-order pole and step-response comparison at natural frequency 2 rad/s](../assets/poles.png)

The static example links the labelled pole positions with the corresponding
response. The shaded band marks output 0.98–1.02 for a unit step.

![Damping ratio changes from 0.1 to 1.2 with natural frequency fixed at 2 rad/s](../assets/poles.gif)

The animation sweeps $\zeta=0.1\rightarrow1.2$ at $\omega_n=2$ rad s$^{-1}$.
It passes through underdamping, critical damping, and overdamping. Observe the
movement of both poles rather than judging damping from the response alone.

To recreate it in the app, select **Record GIF**, capture the initial state at
$\zeta=0.1$, change only $\zeta$ to 1.2, and capture the final state. Keep
**Second order**, **Same natural frequency**, **Step**, the time window, and
comparison options unchanged. Choose a duration between 3 and 8 seconds,
select **Create GIF**, then **Download GIF**. The GIF is a parameter sweep of
separate systems; its playback time is different from the response time axis.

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

This example requires MATLAB Control System Toolbox. It uses the same
transfer functions and parameters; MATLAB execution was not part of the
Python environment validation.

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
- Can two systems have the same exponential decay but different peak times?
- Why is a first-order response's final value sensitive to whether the
  numerator is 1 or $a$?

Compare your answers with the parameter-variation figure in Lecture 5 and
the overshoot and settling-time expressions in Lecture 6.
