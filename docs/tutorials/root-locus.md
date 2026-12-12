# Root locus: gain, pole motion and a stability crossing

[Tutorial home and interactive workflow](../README.md)

Lectures 7–9 connect the Routh–Hurwitz test, pole locations and feedback design.
Root-locus analysis makes that connection visible: increasing gain moves the
characteristic roots and changes the response to a reference step. The simple
three-pole example below applies the same method as the crossing example in the
supplied Lecture 8 notes; the plants and numerical crossing gains are different.

## Equations

The open-loop plant and unity negative-feedback transfer function are

$$
G_0(s)=\frac{N(s)}{D(s)}=\frac{1}{s(s+1)(s+2)},\qquad
T(s)=\frac{KG_0(s)}{1+KG_0(s)}
=\frac{K}{s^3+3s^2+2s+K}.
$$

Here $K\geq0$ is a scalar loop gain, the input is a unit reference step, and all
initial conditions are zero. The root locus solves the **complete characteristic
equation**, rather than cancelling factors in an input–output transfer function:

$$
D(s)+KN(s)=s^3+3s^2+2s+K=0.
$$

The Routh first column is

$$
1,\quad 3,\quad \frac{6-K}{3},\quad K.
$$

All entries are positive for $0<K<6$. At the boundary,

$$
K=6:\qquad (s+3)(s^2+2)=0,
\qquad s=-3,\;\pm j\sqrt2.
$$

The imaginary pair has no exponential decay. This boundary is neither
asymptotically stable nor BIBO stable. For $K>6$, two roots lie in the right half
plane and the response grows. At $K=0$, the characteristic roots are $0,-1,-2$,
the locus start points; the zero-initial-condition **reference response is zero**
because $T(s)=0$. These are distinct observations.

There are three branches and no finite open-loop zeros. The real-axis segments
are $(-\infty,-2)$ and $(-1,0)$. The asymptote centroid and angles are

$$
\sigma_a=\frac{0-1-2}{3}=-1,\qquad
\theta_a=60^\circ,\;180^\circ,\;300^\circ.
$$

## Engineering interpretation

Suppose gain is available to tune the transient response of this fixed plant.
The objective is reference tracking with decaying free modes; the failure to
avoid is a fast-looking initial movement followed by sustained or growing
oscillation. In this type-one loop, every stable positive gain already gives
zero unit-step steady-state error, so that error alone cannot select a good gain.

| Quantity | Values in the example | Purpose |
|---|---|---|
| Gain $K$ | 3, 6, 8; animated sweep 0→8 | Stable comparison, boundary, unstable comparison |
| Initial conditions | Zero | Isolate the reference-step response |
| Reference | Unit step | Compare the same tracking task |
| Response interval | 0–4 s | Show early transient; extend to 12 s to check longer behaviour |
| Animation playback | 8 s, repeating | Compare parameter settings rather than advance physical time |

![Root locus and reference response at the K=6 stability boundary](../assets/root-locus.png)

The figure at $K=6$ links the imaginary-axis roots to a response that does not
settle. The crosses are the open-loop poles; the selected markers are roots of
$D+KN$. Green real-axis guides and dotted asymptotes explain the shape of the
blue locus. They describe geometry, not extra poles or time-domain trajectories.

Compare $K=3$ with $K=8$: the conjugate pair moves from the left half plane into
the right half plane. This predicts decay versus growth before a response is
simulated. Keep the same pole-plane scale across the comparison so that motion
near the imaginary axis is visible; distant asymptote tips should not determine
the useful zoom. At $K=0$, check both the locus start points and the zero reference
response rather than interpreting zero output as proof of internal stability.

![Gain sweep from K=0 to K=8 through the root-locus stability crossing](../assets/root-locus.gif)

The repeating **8 s parameter loop** sweeps $K$ from 0 to 8. Each frame is a
separate constant-gain calculation over 0–4 s of physical response time, not a
simulation in which a controller changes its gain during one run. Fixed axes
let the root crossing and its associated response be compared directly.

Before accepting a gain, calculate all roots of the complete characteristic
polynomial and inspect a sufficiently long response. A finite plotted locus
does not show its infinite-gain limit, and one short transient does not prove
settling. For this example, $0<K<6$ is necessary for asymptotic stability; a
particular stable gain still needs a separate transient-performance assessment.

The notes also use $G_0(s)=1/(s^3+5s^2+8s+6)$, whose crossing is $K=34$ at
$s=\pm2\sqrt2j$. Applying a crossing gain from one plant to the other is incorrect.
For the related frequency-domain view, see [Margins and compensation](compensation.md).

## Standalone Python calculations

Run the following with Python, NumPy, Matplotlib and python-control installed.
It uses public numerical APIs and checks the characteristic roots independently
of the reference-response calculation. No app module or downloaded note is needed.

```python
import control as ct
import matplotlib.pyplot as plt
import numpy as np

numerator = np.array([1.0])
denominator = np.array([1.0, 3.0, 2.0, 0.0])
plant = ct.tf(numerator, denominator)

def characteristic_roots(gain):
    # polyadd aligns descending-power coefficient arrays of different lengths.
    return np.roots(np.polyadd(denominator, gain * numerator))

np.testing.assert_allclose(np.sort(characteristic_roots(0.0)), [-2, -1, 0])
boundary = characteristic_roots(6.0)
for expected in [-3.0, 1j * np.sqrt(2), -1j * np.sqrt(2)]:
    assert np.min(np.abs(boundary - expected)) < 1e-10
assert np.all(characteristic_roots(3.0).real < 0)
assert np.count_nonzero(characteristic_roots(8.0).real > 1e-8) == 2

gains = np.unique(np.r_[np.linspace(0, 15, 1000), 3.0, 6.0, 8.0])
loci = np.asarray(ct.root_locus_map(plant, gains=gains).loci)
time = np.linspace(0, 4, 1200)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.7))
for branch in range(loci.shape[1]):
    axes[0].plot(loci[:, branch].real, loci[:, branch].imag,
                 color="steelblue", label="Root locus" if branch == 0 else None)
axes[0].scatter([0, -1, -2], [0, 0, 0], marker="x", s=70,
                color="black", label="Open-loop poles")
for gain, color in [(3.0, "green"), (6.0, "darkorange"), (8.0, "crimson")]:
    poles = characteristic_roots(gain)
    axes[0].scatter(poles.real, poles.imag, color=color, label=f"K={gain:g}")
    result = ct.step_response(ct.feedback(gain * plant, 1), time)
    axes[1].plot(result.time, np.asarray(result.outputs).squeeze(),
                 color=color, label=f"K={gain:g}")
# Zero gain needs no differential-equation solver: y(t) is identically zero.
axes[1].plot(time, np.zeros_like(time), "k:", label="K=0: zero reference response")
axes[0].axvline(0, color="grey", linewidth=0.8)
axes[0].axhline(0, color="grey", linewidth=0.8)
axes[0].set(title="Characteristic roots as gain changes",
            xlabel="Real part (1/s)", ylabel="Imaginary part (rad/s)")
axes[0].set_aspect("equal", adjustable="box")
axes[1].axhline(1, color="grey", linestyle="--", label="Unit reference")
axes[1].set(title="Unit-reference step, zero initial conditions",
            xlabel="Time (s)", ylabel="Output")
for ax in axes:
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
fig.tight_layout()
print("K=6 characteristic roots:", boundary)
plt.show()
```

## Equivalent MATLAB calculations

This standalone script requires MATLAB's **Control System Toolbox**. It has not
been executed in the cloud environment, where MATLAB is unavailable.

```matlab
clear; close all;
N = 1;
D = [1 3 2 0];
G0 = tf(N, D);
% Pad the numerator before adding complete descending-power polynomials.
characteristic = @(K) D + [zeros(1, numel(D)-numel(N)), K*N];
assert(max(abs(sort(roots(characteristic(0))) - [-2; -1; 0])) < 1e-10);
p6 = roots(characteristic(6));
expected = [-3; 1i*sqrt(2); -1i*sqrt(2)];
for j = 1:numel(expected)
    assert(min(abs(p6 - expected(j))) < 1e-10);
end
assert(all(real(roots(characteristic(3))) < 0));
assert(sum(real(roots(characteristic(8))) > 1e-8) == 2);

figure;
rlocus(G0, linspace(0, 15, 1000));
hold on;
for K = [3 6 8]
    poles = roots(characteristic(K));
    plot(real(poles), imag(poles), 'o', 'MarkerSize', 8);
end
grid on;
title('Characteristic roots; selected gains K=3, 6, 8');
xlabel('Real part (1/s)'); ylabel('Imaginary part (rad/s)');

t = linspace(0, 4, 1200);
figure; hold on;
for K = [3 6 8]
    [y, tout] = step(feedback(K*G0, 1), t);
    plot(tout, y, 'DisplayName', sprintf('K=%g', K));
end
plot(t, zeros(size(t)), 'k:', 'DisplayName', 'K=0: zero reference response');
plot(t, ones(size(t)), 'k--', 'DisplayName', 'Unit reference');
grid on; legend('show');
title('Unit-reference step, zero initial conditions');
xlabel('Time (s)'); ylabel('Output');
disp('K=6 characteristic roots:'); disp(p6);
```
