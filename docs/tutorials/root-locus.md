# Root locus: gain, pole motion and a stability crossing
[Tutorial home and interactive workflow](../README.md)

Lectures 7–9 connect the Routh–Hurwitz test, pole locations and feedback design. Vary the gain to relate movement of the characteristic roots to changes in the reference-step response. The simple three-pole example below uses $1/[s(s+1)(s+2)]$. The supplied Lecture 8 notes also apply the crossing method to $1/(s^3+5s^2+8s+6)$, discussed below.
## Equations
The open-loop plant and unity negative-feedback transfer function are
<!-- -->
$$
G_0(s)=\frac{N(s)}{D(s)}=\frac{1}{s(s+1)(s+2)},\qquad
T(s)=\frac{KG_0(s)}{1+KG_0(s)}
=\frac{K}{s^3+3s^2+2s+K}.
$$
<!-- -->
Here $K\geq0$ is a scalar loop gain, the input is a unit reference step, and all initial conditions are zero. Obtain the root locus from the **complete characteristic equation**, retaining all of its roots:
<!-- -->
$$
D(s)+KN(s)=s^3+3s^2+2s+K=0.
$$
<!-- -->
The Routh first column is
<!-- -->
$$
1,\quad 3,\quad \frac{6-K}{3},\quad K.
$$
<!-- -->
All entries are positive for $0<K<6$. At the boundary,
<!-- -->
$$
K=6:\qquad (s+3)(s^2+2)=0,
\qquad s=-3,\quad \pm j\sqrt2.
$$
<!-- -->
The imaginary pair supports sustained oscillation. Its poles on the imaginary axis violate the requirements for asymptotic and BIBO stability. For $K>6$, two roots lie in the right half plane and the response grows. At $K=0$, the characteristic roots $0,-1,-2$ locate the locus start points, and the zero-initial-condition **reference response is zero** because $T(s)=0$.

There are three branches and no finite open-loop zeros. The real-axis segments are $(-\infty,-2)$ and $(-1,0)$. The asymptote centroid and angles are
<!-- -->
$$
\sigma_a=\frac{0-1-2}{3}=-1,\qquad
\theta_a=60^\circ,\quad 180^\circ,\quad 300^\circ.
$$
<!-- -->
## Engineering interpretation
Gain adjustment tunes the transient response of this fixed plant. The design objective combines reference tracking with decaying free modes and acceptable oscillation. In this type-one loop, every stable positive gain gives zero unit-step steady-state error. Gain selection therefore depends on the required transient performance as well as stability.

| Quantity | Values in the example | Purpose |
|---|---|---|
| Gain $K$ | 3, 6, 8; animated sweep 0→8 | Stable comparison, boundary, unstable comparison |
| Initial conditions | Zero | Isolate the reference-step response |
| Reference | Unit step | Compare the same tracking task |
| Response interval | 0–4 s | Show early transient; extend to 12 s to check longer behaviour |
| Animation playback | 8 s, repeating | Compare separate constant-gain models |

![Root locus and reference response at the K=6 stability boundary](../assets/root-locus.png)

The figure at $K=6$ links the imaginary-axis roots to sustained oscillation. The crosses are the open-loop poles; the selected markers are roots of $D+KN$. Green real-axis guides and dotted asymptotes explain the shape of the blue locus. These guides describe the geometric constraints on the branches.

Compare $K=3$ with $K=8$: the conjugate pair moves from the left half plane into the right half plane. This predicts decay versus growth before a response is simulated. A common pole-plane scale keeps motion near the imaginary axis visible throughout the comparison. At $K=0$, the complete characteristic roots identify a mode at the origin while the reference response remains zero. Assessing internal stability requires the characteristic-root calculation.

![Gain sweep from K=0 to K=8 through the root-locus stability crossing](../assets/root-locus.gif)

The repeating **8 s parameter loop** sweeps $K$ from 0 to 8. Each frame is a separate constant-gain calculation over 0–4 s of physical response time. Fixed axes let the root crossing and its associated response be compared directly throughout the parameter sweep.

Before accepting a gain, calculate all roots of the complete characteristic polynomial and inspect a sufficiently long response. The plotted locus covers a finite gain interval; its asymptotes describe the infinite-gain behaviour. For this example, $0<K<6$ gives asymptotic stability. A settling-time estimate also requires a response interval long enough to observe the final decay.

The notes also use $G_0(s)=1/(s^3+5s^2+8s+6)$, whose crossing is $K=34$ at $s=\pm2\sqrt2j$. Each crossing gain follows from its own characteristic polynomial. For the related frequency-domain view, see [Margins and compensation](compensation.md).
## Python calculations
This example calculates the characteristic roots and one reference-step response. Coefficients are stored in descending powers of $s$: `[1, 3, 2, 0]` means $s^3+3s^2+2s$. `numpy.roots` calculates its roots; these are the characteristic modes whose real parts determine decay or growth.

```python
import control as ct
import numpy as np

N = np.array([1.0])
D = np.array([1.0, 3.0, 2.0, 0.0])
plant = ct.tf(N, D)  # tf interprets numerator/denominator coefficients.
K = 3.0             # Change the loop gain while retaining the same plant.

# polyadd aligns coefficients: D + K*N is the full characteristic polynomial.
characteristic = np.polyadd(D, K*N)
poles = np.roots(characteristic)
stable = np.all(poles.real < -1e-9)
print("Characteristic coefficients:", characteristic)
print("Characteristic roots (1/s):", poles, "; stable:", stable)

# feedback closes the unity negative-feedback loop: KG/(1 + KG).
closed = ct.feedback(K*plant, 1, sign=-1)
time = np.linspace(0.0, 12.0, 601)  # Physical time in seconds.
response = ct.step_response(closed, time)  # Unit reference, initial rest.
output = np.asarray(response.outputs).squeeze()  # One output per time point.
print("First and last displayed output:", output[0], output[-1])
if stable:
    final = float(ct.dcgain(closed))  # The stable model's theoretical final value.
    print("Final output:", final, "; unit-reference error:", 1.0-final)

# Open-loop characteristic roots give the starting locations for this plant.
print("Open-loop characteristic roots:", np.roots(D))
```

Change `K` to 6 and then 8. Which root property changes at the boundary, and how should it affect the long response? The last displayed sample is an observation at 12 s. A final-value calculation additionally requires a stable loop. If you change `N` or `D`, derive the new stability boundary from that plant's characteristic polynomial. At `K=0`, use `np.roots(D)` for the locus start points and calculate the zero reference response separately.
## MATLAB calculations
This equivalent script requires **Control System Toolbox**. It remains unexecuted in MATLAB in this environment. MATLAB arrays use one-based indexing: `y(1)` is the first sample and `y(end)` is the last.

```matlab
clear;
N = 1;
D = [1 3 2 0];
plant = tf(N, D);  % Coefficients are in descending powers of s.
K = 3;

% Pad K*N to align its constant term with D's constant term.
characteristic = D + [zeros(1, numel(D)-numel(N)), K*N];
p = roots(characteristic);  % Characteristic roots govern decay or growth.
stable = all(real(p) < -1e-9);
disp('Characteristic coefficients and roots:');
disp(characteristic); disp(p);

% feedback(...,-1) gives the unity negative-feedback reference response.
closed = feedback(K*plant, 1, -1);
t = linspace(0, 12, 601)';   % Column of physical time points in seconds.
[y, tout] = step(closed, t); % Unit reference and zero initial state.
fprintf('First and last output: %.6f, %.6f\n', y(1), y(end));
if stable
    final = dcgain(closed); % Theoretical final output of this stable loop.
    fprintf('Final output: %.6f; reference error: %.6f\n', final, 1-final);
end

% The open-loop characteristic roots locate this plant's locus start points.
disp('Open-loop characteristic roots:'); disp(roots(D));
```
