# Sampling: aliases, held signals and numerical pole maps

[Tutorial home and interactive workflow](../README.md)

Lectures 10–13 explain why a digital controller must be assessed at its chosen
sampling period. The examples below separate two issues:
different continuous signals can share samples, and a numerical integration rule
can make a stable continuous model unstable. These experiments distinguish loss
of signal information from numerical approximation error.

## Equations

For a zero-phase cosine with frequency $f$ Hz, sampled at $f_s$ samples/s,

$$
x(t)=\cos(2\pi ft),\qquad T=1/f_s,\qquad
x_k=\cos(2\pi fk/f_s).
$$

Frequencies that differ by a multiple of $f_s$ share samples; cosine also hides
the sign of frequency. The displayed alias is in $[0,f_s/2]$:

$$
f_{\rm alias}=\left|\left((f+f_s/2)\bmod f_s\right)-f_s/2\right|.
$$

At $f=70$ Hz and $f_s=100$ Hz, this gives 30 Hz. The curves differ between
samples. A zero-order hold keeps each sample constant until the next update;
it does not reconstruct the original 70 Hz cosine. Its response, normalised to
unity DC gain, is

$$
H_{\rm hold}(j\omega)=e^{-j\omega T/2}
\frac{\sin(\omega T/2)}{\omega T/2}.
$$

Below the first hold zero, its phase is $-\omega T/2$ radians. Thus
$\omega_c=20$ rad/s and $f_s=100$ Hz give a phase contribution of
$-0.1$ rad, or $-5.73^\circ$. A separate one-sample computation delay adds
$-\omega T$, not another half-sample delay. Limiting the hold contribution to
$5^\circ$ requires $T\leq8.73$ ms, or $f_s\geq114.6$ Hz. Ideal reconstruction
of a signal band-limited to 70 Hz additionally requires **$f_s>140$ Hz**; meeting
the hold-phase condition alone is insufficient.

For the separate free-decay experiment, $\dot x=-ax$, $a>0$, with $x_0=1$ and
zero input. Each method gives $x_k=z^k x_0$:

$$
z_{\rm exact}=e^{-aT},\quad z_{\rm FE}=1-aT,\quad
z_{\rm BE}=\frac{1}{1+aT},\quad
z_{\rm trap}=\frac{1-aT/2}{1+aT/2}.
$$

A sampled free mode decays only when $|z|<1$. Exact sampling preserves stability
for every positive $T$. Forward Euler needs $0<aT<2$: with $a=1$, $T=2$ puts its
pole at $-1$, and $T=3$ puts it at $-2$. Stability of an approximation does not
guarantee accurate decay; backward Euler and trapezoidal results also change with $T$.

## Engineering interpretation

A digital loop needs samples that retain the intended signal information and
a sampled model that represents the plant usefully. Avoid treating these as one
test: an accurate integrator cannot undo aliasing, and a high sample rate does
not excuse an incorrect discrete model. First identify the signal bandwidth and
phase budget, then examine the pole map and response of the chosen implementation.

| Quantity | Values in the example | Purpose |
|---|---|---|
| Cosine $f$, sampling rate $f_s$ | 70 Hz, 100 Hz | Demonstrate a 30 Hz alias |
| Signal interval | 0–0.1 s | Resolve continuous curves between samples |
| Crossover $\omega_c$ | 20 rad/s | Quantify hold-phase loss separately |
| Continuous decay $a$ | 1 s⁻¹, $x_0=1$, zero input | Compare the same free mode |
| Pole-map period $T$ | 0.5, 2, 3 s; animated sweep 0.5→3 s | Cross Forward Euler's stability boundary |
| GIF response view | 0–15 s of physical time | Keep the early free-response samples visible at a common scale |
| Animation playback | 8 s, repeating | Compare periods; the physical axes retain their own units |

![A 70 Hz cosine and its 30 Hz alias share samples at 100 samples per second](../assets/sampling.png)

The static figure shows why a measurement alone cannot distinguish the 70 Hz
cosine from the 30 Hz cosine: every sample lies on both continuous curves.
The staircase represents held samples, not ideal reconstruction. To design an
anti-aliasing measurement chain, check the maximum analogue signal frequency,
allow an appropriate filter transition band, and choose the sample rate above
the strict reconstruction limit. At 115 Hz, the hold-phase allowance at 20 rad/s
is met, but a 70 Hz measurement still fails the separate Nyquist condition.

The next experiment has no sinusoidal input. It compares free-decay multipliers
for $\dot x=-x$. At $T=0.5$ s all four multipliers have magnitude below one.
At $T=2$ s, Forward Euler reaches $-1$, giving sustained alternation. At $T=3$ s
it reaches $-2$, giving alternating growth, while the exact pole stays positive
inside the unit circle. Keep the circle and $z=-2$ visible on the same scale;
zooming around zero alone would hide the instability mechanism.

![Exact and approximate pole maps as T increases from 0.5 to 3 seconds with a=1](../assets/sampling.gif)

The repeating **8 s parameter loop** sweeps $T$ from 0.5 to 3 s at fixed $a=1$.
Each frame recomputes a separate discrete model. Playback time is neither the
sample interval nor elapsed time in one physical run. The response plot shows
actual state values in a fixed 0–15 s view. Stable or boundary sequences can have
later samples outside that view; their disappearance beyond 15 s does not mean
that a mode has decayed. Separately, a shorter computed display sequence and its
omitted-samples label prevent explosive growth from hiding other methods. The
standalone calculations below retain their complete selected sample sequences.

Check $|z|$ for stability, compare the multiplier with $e^{-aT}$ for accuracy,
and compare the resulting time histories. Stable Backward Euler and trapezoidal
models can still have inaccurate decay or alternating signs. In an actual
feedback loop, also include hold and computation delay, check the complete
sampled-loop poles, and keep frequency units consistent: $\omega=2\pi f$.
For the continuous-pole interpretation, see [Poles and time response](poles.md).

## Standalone Python calculations

This script uses NumPy, Matplotlib and python-control, without importing the app.
It checks the numerical values, draws the aliasing experiment and compares the
four mappings. As in the app, explosive free modes use a shorter displayed
sequence with actual sample values; no amplitude clipping or normalisation is used.

```python
import control as ct
import matplotlib.pyplot as plt
import numpy as np

f, fs, duration, wc = 70.0, 100.0, 0.1, 20.0
T = 1 / fs
alias = abs((f + fs/2) % fs - fs/2)
t = np.linspace(0, duration, 4000)
tk = np.arange(int(duration * fs) + 1) / fs
xk = np.cos(2 * np.pi * f * tk)
assert alias == 30.0
np.testing.assert_allclose(xk, np.cos(2*np.pi*alias*tk), atol=1e-13)
hold = np.exp(-1j * wc*T/2) * np.sinc(wc*T / (2*np.pi))
loss_deg = -np.angle(hold, deg=True)
assert np.isclose(loss_deg, 5.7295779513)
assert np.isclose(abs(hold), 0.9983341665)
print(f"Alias: {alias:g} Hz; hold phase: {-loss_deg:.3f} degrees")

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(t, np.cos(2*np.pi*f*t), label="Original: 70 Hz")
ax.plot(t, np.cos(2*np.pi*alias*t), "--", label="Alias: 30 Hz")
ax.plot(tk, xk, "o", label="Shared samples")
ax.step(tk, xk, where="post", alpha=0.6, label="Zero-order hold")
ax.set(title="70 Hz and 30 Hz at 100 samples/s", xlabel="Time (s)", ylabel="Amplitude")
ax.grid(alpha=0.25)
ax.legend()
fig.tight_layout()

a = 1.0
continuous = ct.ss([[-a]], [[1.0]], [[1.0]], [[0.0]])
methods = ["Exact", "Forward Euler", "Backward Euler", "Trapezoidal"]
fig, axes = plt.subplots(2, 3, figsize=(13, 7))
theta = np.linspace(0, 2*np.pi, 300)
for column, T in enumerate([0.5, 2.0, 3.0]):
    poles = np.array([np.exp(-a*T), 1-a*T, 1/(1+a*T),
                      (1-a*T/2)/(1+a*T/2)])
    sampled = ct.sample_system(continuous, T, method="zoh")
    np.testing.assert_allclose(ct.poles(sampled), [poles[0]])
    if T == 2:
        assert poles[1] == -1
    if T == 3:
        assert poles[1] == -2
    largest = max(abs(poles))
    count = 21 if largest <= 1 else min(21, max(2, int(np.floor(np.log(20)/np.log(largest))) + 1))
    k = np.arange(count)
    axes[0, column].plot(np.cos(theta), np.sin(theta), "k:")
    for name, pole in zip(methods, poles):
        axes[0, column].plot(pole, 0, "o", label=f"{name}: {pole:.3g}")
        axes[1, column].plot(k*T, pole**k, "o-", label=name)
    axes[0, column].set(title=f"a=1, T={T:g} s", xlabel="Re(z)", ylabel="Im(z)")
    axes[0, column].set_aspect("equal", adjustable="box")
    axes[1, column].set(title=f"First {count} of 21 free-response samples",
                        xlabel="Time (s)", ylabel="State x[k], x[0]=1")
    for row in [0, 1]:
        axes[row, column].grid(alpha=0.25)
        axes[row, column].legend(fontsize=7)
    print(f"T={T:g} s: {dict(zip(methods, poles))}")
fig.tight_layout()
plt.show()
```

## Equivalent MATLAB calculations

This standalone script requires **Control System Toolbox** for `ss`, `c2d` and
`pole`. It has not been executed in the cloud environment, where MATLAB is unavailable.

```matlab
clear; close all;
f = 70; fs = 100; duration = 0.1; wc = 20;
T = 1/fs;
alias = abs(mod(f + fs/2, fs) - fs/2);
t = linspace(0, duration, 4000);
tk = (0:floor(duration*fs))/fs;
xk = cos(2*pi*f*tk);
assert(alias == 30);
assert(max(abs(xk - cos(2*pi*alias*tk))) < 1e-12);
q = wc*T/2;
Hhold = exp(-1i*q)*sin(q)/q;
assert(abs(-angle(Hhold)*180/pi - 5.7295779513) < 1e-8);
figure; hold on;
plot(t, cos(2*pi*f*t), 'DisplayName', 'Original: 70 Hz');
plot(t, cos(2*pi*alias*t), '--', 'DisplayName', 'Alias: 30 Hz');
plot(tk, xk, 'o', 'DisplayName', 'Shared samples');
stairs(tk, xk, 'DisplayName', 'Zero-order hold');
grid on; legend('show'); xlabel('Time (s)'); ylabel('Amplitude');
title('70 Hz and 30 Hz at 100 samples/s');

a = 1;
Gc = ss(-a, 1, 1, 0);
periods = [0.5 2 3];
names = {'Exact', 'Forward Euler', 'Backward Euler', 'Trapezoidal'};
theta = linspace(0, 2*pi, 300);
figure;
for j = 1:numel(periods)
    T = periods(j);
    z = [exp(-a*T), 1-a*T, 1/(1+a*T), (1-a*T/2)/(1+a*T/2)];
    assert(abs(pole(c2d(Gc, T, 'zoh')) - z(1)) < 1e-12);
    if T == 2, assert(z(2) == -1); end
    if T == 3, assert(z(2) == -2); end
    largest = max(abs(z)); count = 21;
    if largest > 1
        count = min(21, max(2, floor(log(20)/log(largest)) + 1));
    end
    n = 0:count-1;
    subplot(2, 3, j); hold on;
    plot(cos(theta), sin(theta), 'k:', 'HandleVisibility', 'off');
    for m = 1:4
        plot(z(m), 0, 'o', 'DisplayName', sprintf('%s: %.3g', names{m}, z(m)));
    end
    axis equal; grid on; legend('show', 'FontSize', 7);
    xlabel('Re(z)'); ylabel('Im(z)'); title(sprintf('a=1, T=%g s', T));
    subplot(2, 3, j+3); hold on;
    for m = 1:4
        plot(n*T, z(m).^n, 'o-', 'DisplayName', names{m});
    end
    grid on; legend('show', 'FontSize', 7);
    xlabel('Time (s)'); ylabel('State x[k], x[0]=1');
    title(sprintf('First %d of 21 free-response samples', count));
end
```
