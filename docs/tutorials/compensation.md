# Margins and compensation
[Tutorial home and interactive workflow](../README.md)
## Summary and place in the course
Lectures 9 and 14–16 connect compensator pole/zero placement with frequency response and closed-loop behaviour. These examples examine PI, lead, lag, and proportional control. A chosen crossover and controller shape are assessed through margins, characteristic roots, and the step response.

The important design habit is to check the whole loop after changing a controller. A compensator changes magnitude as well as phase, so preserving a selected crossover generally requires a gain adjustment. Stability assessment also requires the complete set of closed-loop characteristic roots.
## Equations and parameter meanings
For unity negative feedback, the app uses
<!-- -->
$$
L(s)=C(s)P(s),\qquad T(s)=\frac{L(s)}{1+L(s)},\qquad
S(s)=\frac{1}{1+L(s)}.
$$
<!-- -->
If $F(s)$ denotes the controller shape before scalar gain $K$, the gain required at the selected crossover $\omega_c$ is
<!-- -->
$$
K=\frac{1}{|F(j\omega_c)P(j\omega_c)|}.
$$
<!-- -->
This enforces unity magnitude at the selected frequency. Additional crossovers can be found by inspecting the complete frequency response. Their margins and the complete characteristic polynomial together support the stability assessment.

PI uses $C(s)=K_p(1+\omega_i/s)$, with $K_i=K_p\omega_i$. For the Lecture 15 worked design,
<!-- -->
$$
P(s)=\frac1{s+1},\quad \omega_i=0.2,\quad\omega_c=2,
\quad K_p=\frac{\sqrt5}{\sqrt{1+(0.2/2)^2}}\approx2.22497.
$$
<!-- -->
Thus $K_i\approx0.444994$ and $\mathrm{PM}=180^\circ-\tan^{-1}(2)-\tan^{-1}(0.1) \approx110.8545^\circ$. The closed-loop characteristic polynomial is $s^2+(1+K_p)s+K_i$; its coefficients are positive, giving stability. Integral action gives zero steady-state unit-step error for this stable loop.

The lead shape is normalised to unity DC gain:
<!-- -->
$$
F_{\rm lead}(s)=\frac{1+s/z}{1+s/p},\quad
\alpha=\frac{1-\sin\phi_{\max}}{1+\sin\phi_{\max}},\quad
z=\omega_m\sqrt\alpha,\quad p=\frac{\omega_m}{\sqrt\alpha}.
$$
<!-- -->
Here $0<z<p$, $\phi_{\max}$ is maximum phase lead, and $\omega_m$ is the frequency where it occurs. At $\phi_{\max}=30^\circ$ and $\omega_m=4$ rad s$^{-1}$, $\alpha=1/3$, $z\approx2.3094$, $p\approx6.9282$, and $|F(j\omega_m)|=\sqrt3$.

The lag shape is $F_{\rm lag}(s)=(s+z)/(s+p)$ with $0<p<z$. It has unity high-frequency gain and DC boost $z/p$. For $z=0.2$, $p=0.02$, the boost is 10 and phase at 2 rad s$^{-1}$ is about $-5.14^\circ$. Positive corner parameters describe negative real pole/zero locations. Frequencies are in rad s$^{-1}$; lead angles are in degrees.
## Engineering method and interpretation
Begin with the steady-state requirement and intended crossover, then select a controller shape and include its exact magnitude when setting scalar gain. Check every crossover, the characteristic roots, and the time response before accepting a design. These checks relate the local frequency-domain design to the complete loop's stability and transient performance.

| Quantity | Static PI design | Animated lead design |
|---|---|---|
| Plant | $1/(s+1)$ | Same |
| Controller shape | $1+0.2/s$ | $(1+s/z)/(1+s/p)$ |
| Design target $\omega_c$ | 2 rad s$^{-1}$ | Fixed at 2 rad s$^{-1}$ |
| Shape parameter | PI zero 0.2 rad s$^{-1}$ | Maximum lead $5^\circ$ to $60^\circ$ |
| Lead centre $\omega_m$ | — | Fixed at 4 rad s$^{-1}$ |
| Scalar gain | $K_p\approx2.22497$ | Recomputed for each lead shape |
| Physical response window | 30 s | Fixed at 3 s |
| Animation playback | — | 8 s, looping |

For the PI design, $K_i\approx0.444994$ eliminates unit-step error in the stable closed loop. The phase margin is approximately $110.85^\circ$. Moving the PI zero closer to crossover increases its phase penalty, so greater integral action should be weighed against transient performance. Step error and settling time are separate design requirements.

![PI crossover design with plant 1/(s+1), zero 0.2 and intended crossover 2 rad/s](../assets/compensation.png)

The static figure shows the Lecture 15 PI design. Its proportional-only comparison retains the same scalar gain and therefore isolates the effect of the controller shape. The characteristic polynomial confirms stability before a final-value argument is used to interpret the step response.

![Lead maximum phase sweeps from 5 to 60 degrees with automatic crossover gain](../assets/compensation.gif)

The eight-second loop illustrates the Lecture 16 lead relationship while holding the design crossover fixed. Increasing maximum lead separates the pole and zero; its magnitude boost also changes, so scalar gain must be recomputed in every frame. Maximum phase occurs at 4 rad s$^{-1}$. The achieved phase margin depends on the compensator's contribution at the chosen crossover of 2 rad s$^{-1}$, evaluated for the current gain.

This experiment exposes a practical trade-off. More lead can improve phase near crossover and its normalised shape also increases high-frequency gain and potential sensitivity to measurement noise. A useful inspection band is 0.01–100 rad s$^{-1}$: it includes the PI corner, target crossover, and all moving lead pole/zero locations. The fixed 3 s response window contains the observed 2% settling of both the compensated and same-gain baseline responses throughout this sweep; the longest is approximately 1.894 s. The separate PI figure uses 30 s to show its slower tail.

The worked lag alternative, $(s+0.2)/(s+0.02)$, gives tenfold DC boost at the cost of approximately $5.14^\circ$ lag at 2 rad s$^{-1}$. Place both corners below crossover, then verify the resulting margin and settling. As a separate stability check, proportional control of $1/[s(s+1)(s+2)]$ reaches the boundary at $K=6$ and is unstable at $K=10$. The sustained oscillation at the boundary and growth above it preclude a stable finite final value. The GIF's 8 s playback is separate from the physical time displayed in each step response.
## Python calculations
Calculate the PI gains required for the chosen crossover, then check the closed-loop poles and unit-step error. The frequency-domain design and the stability calculation use the same plant and controller. This baseline corresponds to the static figure.
```python
import control as ct
import numpy as np
# tf takes numerator and denominator coefficients in descending powers of s.
plant = ct.tf([1], [1, 1])  # P(s) = 1/(s+1).
zero, target = 0.2, 2.0  # PI corner and intended crossover, both in rad/s.
shape = ct.tf([1, zero], [1, 0])  # F(s) = (s+zero)/s.
# Multiplication combines the controller shape and plant in series.
# evalfr evaluates their complex response at s=j*target; 1j denotes the imaginary unit.
kp = 1/abs(ct.evalfr(shape*plant, 1j*target))
ki = kp*zero
loop = kp*shape*plant
# feedback(L, 1) forms L/(1+L): unity negative feedback is the default.
closed = ct.feedback(loop, 1)
# margin returns gain margin as a ratio and phase margin in degrees.
# Its two frequencies are phase crossover, then gain crossover, in rad/s.
gm, pm, phase_cross, gain_cross = ct.margin(loop)
poles = ct.poles(closed)
# For a stable closed loop, dcgain gives the unit-step final output.
final_value = float(ct.dcgain(closed))
step_error = 1-final_value
# Stability is required before interpreting the computed final value.
assert np.all(poles.real < 0)
print(f"Kp={kp:.6f}, Ki={ki:.6f}")
print(f"Phase margin={pm:.4f} degrees at {gain_cross:.4f} rad/s")
print(f"Gain margin ratio={gm:g}; phase crossover={phase_cross:g} rad/s")
print("Closed-loop poles (1/s):", poles)
print(f"Unit-step final output={final_value:g}; steady-state error={step_error:g}")
```
The baseline gives $K_p\approx2.22497$, $K_i\approx0.444994$, and phase margin $110.8545^\circ$. The negative real parts of the closed-loop poles justify the final-value calculation, which gives zero step error. The gain margin is infinite because the loop has no finite $-180^\circ$ phase crossover. The library reports the absent crossing frequency as `nan`.
## MATLAB calculations
This equivalent calculation requires Control System Toolbox. MATLAB execution remains unverified in the Python development environment. MATLAB writes the imaginary unit as `1i`; the sequence of outputs from `margin` matches the Python function used above.
```matlab
% tf takes descending-power numerator and denominator coefficients.
P = tf(1, [1, 1]); % Plant P(s) = 1/(s+1).
zero = 0.2; target = 2; % PI corner and intended crossover in rad/s.
F = tf([1, zero], [1, 0]); % Controller shape F(s) = (s+zero)/s.
% evalfr evaluates the complex response at s=j*target.
Kp = 1/abs(evalfr(F*P, 1i*target));
Ki = Kp*zero;
L = Kp*F*P; % Series combination of controller and plant.
% feedback(L, 1) forms L/(1+L), using unity negative feedback.
T = feedback(L, 1);
% margin gives gain margin as a ratio and phase margin in degrees.
% Frequencies are phase crossover, then gain crossover, both in rad/s.
[gm, pm, phase_cross, gain_cross] = margin(L);
p = pole(T);
% For the stable loop, dcgain gives the unit-step final output.
final_value = dcgain(T);
step_error = 1-final_value;
assert(all(real(p) < 0));
fprintf('Kp=%.6f, Ki=%.6f\n', Kp, Ki);
fprintf('Phase margin=%.4f degrees at %.4f rad/s\n', pm, gain_cross);
fprintf('Gain margin ratio=%g; phase crossover=%g rad/s\n', gm, phase_cross);
disp('Closed-loop poles (1/s):'); disp(p);
fprintf('Unit-step final output=%.3f; steady-state error=%.3f\n', final_value, step_error);
```
## Further calculations
Move the PI zero from 0.2 to 1 rad s$^{-1}$, keeping the intended crossover at 2 rad s$^{-1}$. Recalculate $K_p$ and $K_i$ and explain the change in phase margin. Then hold the original $K_p$ fixed while changing the zero and use `margin` to find the resulting crossover.

For the lead shape specified above, calculate the pole and zero that give $30^\circ$ maximum phase at 4 rad s$^{-1}$. Include the shape's magnitude when setting gain at the target crossover of 2 rad s$^{-1}$. Relate the result to the moving pole and zero in the animation.
