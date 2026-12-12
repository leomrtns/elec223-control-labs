# Bode construction and the meaning of frequency response

[Tutorial home and interactive workflow](../README.md)

## Summary and place in the course

Lecture 14 builds Bode plots by adding the contributions of individual
factors. This activity shows those contributions, their sum, straight-line
approximations, and a sinusoidal input/output probe at one selected frequency.

The connection between the frequency-domain graph and the time-domain
sinusoid is central: a point on the Bode plot describes an amplitude ratio
and a phase difference for a sinusoidal particular solution. The complete
time response also includes the contribution of initial conditions and input
transients. These relationships underpin the compensation designs in Lectures
15–16.

## Equations and parameter meanings

The basic first-order model is

$$
G(s)=\frac{K}{1+s/a}=\frac{Ka}{s+a},\qquad K>0,\ a>0.
$$

The pole is $s=-a$, and $a$ is a positive angular corner frequency in
rad s$^{-1}$. The factor is normalised to unity at DC, so changing $a$ keeps
$G(0)=K$ fixed. At $a=1$, $K=10$, it matches the lecture's $10/(s+1)$ example.
For other $a$, it differs from $K/(s+a)$, whose DC gain is $K/a$.

At the corner frequency,

$$
|G(ja)|=\frac{K}{\sqrt2},\quad
20\log_{10}|G(ja)|=20\log_{10}K-3.0103\text{ dB},\quad
\angle G(ja)=-45^\circ.
$$

The factorised model, including an optional zero and integrator, is

$$
G(s)=\frac{K(1\pm s/b)}{(1+s/a)s^q},\qquad q\in\{0,1\}.
$$

The basic model omits the zero factor. A plus sign gives a zero at $-b$;
a minus sign gives a zero at $+b$. The factors have equal magnitudes and
phase contributions of opposite sign because both are normalised to +1
at DC. The integrator corresponds to $q=1$.

| Factor | Magnitude contribution | Phase contribution |
|---|---|---|
| Positive gain $K$ | $20\log_{10}K$ | $0^\circ$ |
| Pole $1/(1+s/a)$ | $-10\log_{10}[1+(\omega/a)^2]$ | $-\tan^{-1}(\omega/a)$ |
| LHP zero $1+s/b$ | $10\log_{10}[1+(\omega/b)^2]$ | $+\tan^{-1}(\omega/b)$ |
| RHP zero $1-s/b$ | Same as the LHP zero | $-\tan^{-1}(\omega/b)$ |
| Integrator $1/s$ | $-20\log_{10}\omega$ | $-90^\circ$ |

For $u(t)=\sin(\omega t)$, the sinusoidal particular output is

$$
y_p(t)=|G(j\omega)|\sin\bigl(\omega t+\angle G(j\omega)\bigr).
$$

A stable system's transients decay towards that solution. With an
integrator, the zero-initial-condition output can retain a constant offset.
The displayed probe evaluates $y_p$; evaluating the full response additionally
requires this offset and any transient terms.

## Engineering method and interpretation

Use a factorised model to predict where a design changes gain or phase,
then evaluate the exact response near the frequencies that matter. A
straight-line asymptote describes the limiting slopes. Exact evaluation
quantifies the departure from those limits near each corner.

| Quantity | Static example | Animated sweep |
|---|---|---|
| Model | $K/(1+s/a)$ | Same normalised factor |
| Gain $K$ | 10 | Fixed at 10 |
| Pole corner $a$ | 1 rad s$^{-1}$ | 0.2 to 5 rad s$^{-1}$ |
| Probe frequency $\omega$ | 1 rad s$^{-1}$ | Fixed at 1 rad s$^{-1}$ |
| Extra zero / integrator | Absent | Absent |
| Animation playback | — | 8 s, looping |

The static calculation at the corner gives 16.9897 dB, amplitude ratio
$5\sqrt2\approx7.0711$, and phase $-45^\circ$. The 3.0103 dB separation
from the intersecting magnitude asymptotes is the expected corner error.
The sinusoidal probe translates these two Bode coordinates into the relative
amplitude and timing of a measured output.

![Bode construction and sinusoidal probe for K=10 and pole corner 1 rad/s](../assets/bode.png)

The static figure uses the Lecture 14 first-order worked setting. Compare
the exact curve with its asymptote near 1 rad s$^{-1}$, and connect the
phase lag with the displacement of the output sinusoid.

![Pole corner moves from 0.2 to 5 rad/s while gain and probe frequency stay fixed](../assets/bode.gif)

The eight-second loop moves the pole left while preserving DC gain.
At the fixed 1 rad s$^{-1}$ probe, amplitude ratio rises from approximately
1.961 to 9.806 and phase changes from $-78.69^\circ$ to $-11.31^\circ$.
The output follows the input more closely at this frequency as the pole
corner moves above it. The normalised model isolates the effect of increased
bandwidth at fixed low-frequency gain.

The normalisation matters for engineering interpretation: varying $a$ in
$K/(s+a)$ would change DC gain as well. Here the numerator is $Ka$, so the
constant 20 dB low-frequency level is an intentional design constraint.
The displayed 0.01–100 rad s$^{-1}$ band includes all moving corners and
the probe frequency, with sufficient space to identify their limiting slopes.

For further analysis, compare left- and right-half-plane zeros at the same
$b=5$ rad s$^{-1}$. Their opposite phase contributions produce different
feedback behaviour despite equal magnitudes. Adding an integrator illustrates
greater low-frequency gain and a $-90^\circ$ phase penalty. In that case,
interpret the sinusoidal
probe as a particular solution; it omits any offset retained from initial
conditions. The GIF playback time is independent of the sinusoid's time axis.

## Reproduce the calculation in Python

Run this complete example from the repository root. It uses the app's
frequency-response helper, checks the corner value, and saves a labelled
figure to `.cache/tutorials`. Use `MPLBACKEND=Agg` for headless execution.

```python
from pathlib import Path

import control as ct
import matplotlib.pyplot as plt
import numpy as np

from control_labs.model import frequency_response

K, a, b = 10.0, 1.0, 5.0
omega = np.geomspace(0.01, 100.0, 800)
base = ct.tf([K * a], [1.0, a])
value = complex(ct.evalfr(base, 1j))
assert np.isclose(abs(value), K / np.sqrt(2.0))
assert np.isclose(20.0 * np.log10(abs(value)), 16.9897000434)
assert np.isclose(np.angle(value, deg=True), -45.0)
print(f"At 1 rad/s: ratio={abs(value):.4f}, phase={np.angle(value, deg=True):.2f} deg")

# The LHP/RHP factors have the same magnitude at every frequency.
left_zero = ct.tf([1.0 / b, 1.0], [1.0])
right_zero = ct.tf([-1.0 / b, 1.0], [1.0])
left_db, _ = frequency_response(base * left_zero, omega)
right_db, _ = frequency_response(base * right_zero, omega)
np.testing.assert_allclose(left_db, right_db, atol=1e-10)

fig, axes = plt.subplots(3, 1, figsize=(9, 9))
for corner in (0.2, 1.0, 5.0):
    system = ct.tf([K * corner], [1.0, corner])
    magnitude_db, phase_deg = frequency_response(system, omega)
    axes[0].semilogx(omega, magnitude_db, label=f"a={corner:g} rad/s")
    axes[1].semilogx(omega, phase_deg, label=f"a={corner:g} rad/s")
asymptote = 20*np.log10(K) - 20*np.maximum(0, np.log10(omega/a))
axes[0].semilogx(omega, asymptote, "k--", label="a=1 asymptote")
time = np.linspace(0.0, 8*np.pi, 1000)
axes[2].plot(time, np.sin(time), label="Input sin(t)")
axes[2].plot(time, abs(value)*np.sin(time+np.angle(value)),
             label="Particular output at 1 rad/s")
axes[0].set(xlabel="Angular frequency (rad/s)", ylabel="Magnitude (dB)",
            title="K=10; moving a keeps DC gain fixed")
axes[1].set(xlabel="Angular frequency (rad/s)", ylabel="Phase (deg)")
axes[2].set(xlabel="Time (s)", ylabel="Amplitude", title="Probe: a=1 rad/s")
for ax in axes:
    ax.grid(True)
    ax.legend(fontsize=8)
fig.tight_layout()
output = Path(".cache/tutorials")
output.mkdir(parents=True, exist_ok=True)
fig.savefig(output / "bode-python.png", dpi=150)
plt.show()
```

## Equivalent calculation in MATLAB

MATLAB Control System Toolbox is required. This equivalent independent
calculation remains unverified in the Python development environment.

```matlab
clear; close all;
s = tf('s');
K = 10; a = 1; b = 5;
w = logspace(-2, 2, 800);
G = K / (1+s/a);
value = evalfr(G, 1i);
assert(abs(abs(value)-K/sqrt(2)) < 1e-10);
assert(abs(rad2deg(angle(value))+45) < 1e-10);
fprintf('At 1 rad/s: ratio=%.4f, phase=%.2f deg\n', ...
        abs(value), rad2deg(angle(value)));
Zleft = 1+s/b; Zright = 1-s/b;
magLeft = squeeze(abs(freqresp(G*Zleft, w)));
magRight = squeeze(abs(freqresp(G*Zright, w)));
assert(max(abs(magLeft-magRight)) < 1e-10);
figure; tiledlayout(3, 1);
ax1 = nexttile; hold(ax1, 'on');
ax2 = nexttile; hold(ax2, 'on');
ax3 = nexttile; hold(ax3, 'on');
for corner = [0.2, 1, 5]
    F = K / (1+s/corner);
    response = squeeze(freqresp(F, w));
    label = sprintf('a=%g rad/s', corner);
    semilogx(ax1, w, 20*log10(abs(response)), 'DisplayName', label);
    semilogx(ax2, w, rad2deg(unwrap(angle(response))), 'DisplayName', label);
end
t = linspace(0, 8*pi, 1000);
plot(ax3, t, sin(t), 'DisplayName', 'Input sin(t)');
plot(ax3, t, abs(value)*sin(t+angle(value)), ...
     'DisplayName', 'Particular output at 1 rad/s');
xlabel(ax1, 'Angular frequency (rad/s)'); ylabel(ax1, 'Magnitude (dB)');
xlabel(ax2, 'Angular frequency (rad/s)'); ylabel(ax2, 'Phase (deg)');
xlabel(ax3, 'Time (s)'); ylabel(ax3, 'Amplitude');
title(ax1, 'K=10; moving a keeps DC gain fixed');
for ax = [ax1, ax2, ax3]
    grid(ax, 'on'); legend(ax, 'show');
end
```

## Questions to take back to the lectures

- Why does a corner shift horizontally while positive gain shifts magnitude
  vertically without changing phase?
- Why does a right-half-plane zero need phase information to distinguish it
  from its left-half-plane counterpart?
- Why can the sinusoidal particular solution differ from the full response
  of an integrator started from rest?
