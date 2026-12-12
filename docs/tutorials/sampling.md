# Sampling: aliases, held signals and numerical pole maps
[Tutorial home and interactive workflow](../README.md)

Lectures 10–13 explain why a digital controller must be assessed at its chosen sampling period. The examples below separate two issues: different continuous signals can share samples, and a numerical integration rule can make a stable continuous model unstable. These experiments distinguish loss of signal information from numerical approximation error.
## Equations
For a zero-phase cosine with frequency $f$ Hz, sampled at $f_s$ samples/s,
<!-- -->
$$
x(t)=\cos(2\pi ft),\qquad T=1/f_s,\qquad
x_k=\cos(2\pi fk/f_s).
$$
<!-- -->
Frequencies that differ by a multiple of $f_s$ share samples; cosine also hides the sign of frequency. The displayed alias is in $[0,f_s/2]$:
<!-- -->
$$
f_{\rm alias}=\left|\left((f+f_s/2)\bmod f_s\right)-f_s/2\right|.
$$
<!-- -->
At $f=70$ Hz and $f_s=100$ Hz, this gives 30 Hz. The curves differ between samples. A zero-order hold keeps each sample constant until the next update, producing a staircase between measurements. Its response, normalised to unity DC gain, is
<!-- -->
$$
H_{\rm hold}(j\omega)=e^{-j\omega T/2}
\frac{\sin(\omega T/2)}{\omega T/2}.
$$
<!-- -->
Below the first hold zero, its phase is $-\omega T/2$ radians. Thus $\omega_c=20$ rad/s and $f_s=100$ Hz give a phase contribution of $-0.1$ rad, or $-5.73^\circ$. A separate one-sample computation delay adds $-\omega T$ radians. Limiting the hold contribution to $5^\circ$ requires $T\leq8.73$ ms, or $f_s\geq114.6$ Hz. Ideal reconstruction of a signal band-limited to 70 Hz additionally requires **$f_s>140$ Hz**. Both requirements must be met for this measurement and control task.

For the separate free-decay experiment, $\dot x=-ax$, $a>0$, with $x_0=1$ and zero input. Each method gives $x_k=z^k x_0$:
<!-- -->
$$
z_{\rm exact}=e^{-aT},\quad z_{\rm FE}=1-aT,\quad
z_{\rm BE}=\frac{1}{1+aT},\quad
z_{\rm trap}=\frac{1-aT/2}{1+aT/2}.
$$
<!-- -->
A nonzero sampled free mode decays for $|z|<1$. Exact sampling preserves stability for every positive $T$. Forward Euler needs $0<aT<2$: with $a=1$, $T=2$ puts its pole at $-1$, and $T=3$ puts it at $-2$. Approximation accuracy also depends on $T$, including for stable backward Euler and trapezoidal models.
## Engineering interpretation
A digital loop needs samples that retain the intended signal information and a discrete model that represents the plant accurately over the relevant frequencies. Identify the signal bandwidth and phase budget, then examine the pole map and response of the chosen numerical implementation. Signal reconstruction and integration accuracy each require a separate assessment.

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

In the static figure, every sample lies on both the 70 Hz and 30 Hz continuous curves. The staircase shows how those measurements are held between updates. To design an anti-aliasing measurement chain, check the maximum analogue signal frequency, allow an appropriate filter transition band, and choose the sample rate above the strict reconstruction limit. At 115 Hz, the hold-phase allowance at 20 rad/s is met, and reconstruction of a general 70 Hz signal still requires a rate above 140 Hz.

The free-decay experiment evaluates $\dot x=-x$ with zero input and $x_0=1$. At $T=0.5$ s all four multipliers have magnitude below one. At $T=2$ s, Forward Euler reaches $-1$, giving sustained alternation. At $T=3$ s it reaches $-2$, giving alternating growth, while the exact pole stays positive inside the unit circle. A common scale containing the unit circle and $z=-2$ shows the stability boundary and the unstable endpoint together.

![Exact and approximate pole maps as T increases from 0.5 to 3 seconds with a=1](../assets/sampling.gif)

The repeating **8 s parameter loop** sweeps $T$ from 0.5 to 3 s at fixed $a=1$. Each frame recomputes a separate discrete model whose sampling interval is $T$. The response plot shows actual state values in a fixed 0–15 s view. Stable or boundary sequences can continue beyond that interval. The plotted time extent therefore needs to be considered alongside each mode's multiplier. For growing modes, a shorter displayed sequence and its omitted-samples label retain a useful view of all methods. The calculation below prints a short sequence at one selected period.

Check $|z|$ for stability, compare the multiplier with $e^{-aT}$ for accuracy, and compare the resulting time histories. Stable Backward Euler and trapezoidal models can still have inaccurate decay or alternating signs. In an actual feedback loop, also include hold and computation delay, check the complete sampled-loop poles, and keep frequency units consistent: $\omega=2\pi f$. For the continuous-pole interpretation, see [Poles and time response](poles.md).
## Python calculations
Use samples of the two cosines to check aliasing, then calculate one discrete free-decay model. `np.arange(11)` gives the integer sample indices 0 to 10. Multiplying those indices by the sampling period gives their physical times. The measurement period and the pole-mapping period are kept separate in the script because they describe different experiments.

```python
import control as ct
import numpy as np

f, fs, omega_c = 70.0, 100.0, 20.0  # Hz, samples/s, and rad/s.
measurement_T = 1.0/fs
n = np.arange(11)  # Sample indices; the first sample has index zero.
times = n*measurement_T
samples = np.cos(2*np.pi*f*times)
alias = abs((f + fs/2) % fs - fs/2)
np.testing.assert_allclose(samples, np.cos(2*np.pi*alias*times), atol=1e-13)
print("Alias (Hz):", alias, "; measured samples:", samples)

# np.sinc(v) = sin(pi*v)/(pi*v); the exponential gives the half-sample delay.
hold = np.exp(-1j*omega_c*measurement_T/2)*np.sinc(omega_c*measurement_T/(2*np.pi))
print("Normalised hold magnitude:", abs(hold))
print("Hold phase (degrees):", np.angle(hold, deg=True))

a, T = 1.0, 3.0  # Decay rate (1/s) and period (s) for the separate pole map.
# ss(A,B,C,D) specifies dx/dt=-a*x+u and y=x. Free motion has u=0.
continuous = ct.ss([[-a]], [[1.0]], [[1.0]], [[0.0]])
# Exact sampling assumes that each input value is held for the whole interval T.
exact = ct.sample_system(continuous, T, method="zoh")
z_exact = float(ct.poles(exact)[0].real)  # The single discrete mode.
z_euler = 1.0-a*T                       # Forward Euler's approximate mode.
k = np.arange(6)
# Columns: index, time (s), exact state, Euler state; initial state is one.
print(np.column_stack((k, k*T, z_exact**k, z_euler**k)))
assert np.isclose(z_exact, np.exp(-a*T))
print("Exact stable:", abs(z_exact) < 1, "; Euler stable:", abs(z_euler) < 1)
```

For the pole-map calculation, change `T` to 0.5 and then 2 s. How does the sign of `z_euler` affect consecutive samples? Explain the behaviour at $z=-1$. For the measurement calculation, predict the new alias before changing $f$ or $f_s$, then compare it with the calculated value. Compare the required reconstruction rate with the rate allowed by the hold-phase budget. The [aliasing tutorial](aliasing.md) develops the sinusoidal measurement experiment further.
## MATLAB calculations
This script requires **Control System Toolbox**. It remains unexecuted in MATLAB in this environment. `ss` specifies the state equations, `c2d(...,'zoh')` calculates their exact update for a held input, and `pole` returns the discrete multiplier.

```matlab
clear;
f = 70; fs = 100; omega_c = 20;  % Hz, samples/s, and rad/s.
measurement_T = 1/fs;
n = (0:10)';                    % Column of integer sample indices.
times = n*measurement_T;
samples = cos(2*pi*f*times);
alias = abs(mod(f+fs/2, fs)-fs/2);
assert(max(abs(samples-cos(2*pi*alias*times))) < 1e-12);
fprintf('Alias: %g Hz\n', alias); disp(samples);

% Normalised hold: the sinc factor gives magnitude, exp(-i*q) gives delay.
q = omega_c*measurement_T/2;
Hhold = exp(-1i*q)*sin(q)/q;
fprintf('Hold magnitude: %.6f; phase: %.6f degrees\n', abs(Hhold), angle(Hhold)*180/pi);

a = 1; T = 3;                  % Separate free-decay experiment: 1/s and s.
continuous = ss(-a, 1, 1, 0);  % dx/dt=-a*x+u; y=x.
exact = c2d(continuous, T, 'zoh'); % Exact held-input update over T seconds.
z_exact = pole(exact);           % There is one discrete state mode.
z_euler = 1-a*T;                 % Forward Euler approximation.
k = (0:5)';
% Columns contain sample index, time, exact state and Euler state for x0=1.
disp([k, k*T, z_exact.^k, z_euler.^k]);
assert(abs(z_exact-exp(-a*T)) < 1e-12);
fprintf('Exact stable: %d; Euler stable: %d\n', abs(z_exact)<1, abs(z_euler)<1);
```
