# Poles and time response
[Tutorial home and interactive workflow](../README.md)
## Summary and place in the course
Lectures 5–7 connect pole locations with the shape of a response. This activity puts the pole diagram beside the step or impulse response so that a prediction about decay or oscillation can be checked immediately.

The main experiment compares two second-order systems. Holding natural frequency, damping ratio, or real part fixed isolates a different relationship. It supports the lecture discussions of overshoot, peak time, settling time, and the distinction between stability and a response that has settled within the displayed time window.
## Equations and parameter meanings
The second-order model has no zeros and unity DC gain:
<!-- -->
$$
G(s)=\frac{\omega_n^2}{s^2+2\zeta\omega_n s+\omega_n^2}.
$$
<!-- -->
For $0\leq\zeta<1$, its poles are
<!-- -->
$$
p_{1,2}=-\zeta\omega_n\pm j\omega_n\sqrt{1-\zeta^2}.
$$
<!-- -->
| Parameter | Meaning | Unit |
|---|---|---|
| $\zeta$ | Damping ratio | Dimensionless |
| $\omega_n$ | Undamped natural angular frequency | rad s$^{-1}$ |
| $\sigma=\zeta\omega_n$ | Exponential decay rate for underdamped poles | s$^{-1}$ |
| $\omega_d=\omega_n\sqrt{1-\zeta^2}$ | Damped oscillation frequency | rad s$^{-1}$ |

For a unit step from rest, with $0<\zeta<1$,
<!-- -->
$$
\mathrm{OS}_{\text{percent}}=100e^{-\pi\zeta/\sqrt{1-\zeta^2}},\qquad
t_p=\frac{\pi}{\omega_n\sqrt{1-\zeta^2}},\qquad
t_s\approx\frac{4}{\zeta\omega_n}.
$$
<!-- -->
The settling-time expression approximates the 2% criterion for the underdamped model. At $\zeta=0$ oscillations persist. At $\zeta=1$ the poles coincide; above 1 they separate along the negative real axis. The peak-time formula applies over $0<\zeta<1$, where the response has an oscillatory first peak.

The optional first-order model is $G(s)=1/(s+a)$. Its pole is $-a$; for $a>0$, $\tau=1/a$ and the unit-step final output is $1/a$. The lecture's normalised form $a/(s+a)$ has the same time constant and final output 1. Here the numerator remains 1, so changing $a$ changes both decay rate and DC gain. At $a=0$ a step produces a ramp; $a<0$ gives growth.
## Engineering method and interpretation
Specify acceptable overshoot, settling time, and oscillation frequency before comparing responses. A controlled parameter comparison then identifies the effect of each design change and the resulting trade-offs.

| Quantity | Static comparison | Animated sweep |
|---|---|---|
| Model and input | Second order; unit step from rest | Same |
| Natural frequency $\omega_n$ | 2 rad s$^{-1}$ for both systems | Fixed at 2 rad s$^{-1}$ |
| Damping ratio $\zeta$ | 0.4 compared with 0.8 | 0.1 to 1.2; one varying system |
| Response time window | 12 s | Fixed at 12 s |
| Animation playback | — | 8 s, looping |

At fixed $\omega_n$, increasing $\zeta$ from 0.4 to 0.8 reduces overshoot from approximately 25.38% to 1.52%. The first-peak time increases from 1.714 s to 2.618 s, while the approximate 2% settling time decreases from 5 s to 2.5 s. Each measure describes a different aspect of transient performance and should be assessed against its own requirement.

![Second-order pole and step-response comparison at natural frequency 2 rad/s](../assets/poles.png)

The static figure links that overshoot/settling trade-off with the pole locations. The shaded band marks output 0.98–1.02. It helps judge settling only when the response subsequently remains inside the band.

![Damping ratio changes from 0.1 to 1.2 with natural frequency fixed at 2 rad/s](../assets/poles.gif)

The eight-second loop passes through underdamping, critical damping, and overdamping. Below critical damping the poles move around a circle of radius $\omega_n$; beyond it they split along the real axis. For $\zeta>1$ the dominant real pole moves towards the origin and its decay becomes slower. Specifying both overshoot and settling time captures this trade-off.

The common 12 s axis makes the change visible without resizing each frame. At $\zeta=0.1$, the approximate 2% settling time is 20 s, so its early frames show an incompletely settled response. A settling-time assessment requires a longer analysis interval in this case. Each frame represents a separate system's response over the labelled 12 s; the full parameter sweep plays in 8 s.

Two additional controlled comparisons distinguish the underlying effects. At fixed $\zeta$, increasing $\omega_n$ scales response time without changing percentage overshoot. At fixed $\zeta\omega_n$, underdamped systems have the same exponential decay rate and can have different oscillation and peak times. These comparisons help identify which performance measures change under a proposed design adjustment.
## Python calculations
Construct the second-order transfer function from its polynomial coefficients, then relate its poles to the predicted overshoot and the measured step response. The calculation uses public functions from `python-control` and NumPy. Run it with the installed project dependencies.
```python
import control as ct
import numpy as np

zeta, omega_n = 0.4, 2.0  # Dimensionless damping; natural frequency in rad/s.
# tf takes numerator and denominator coefficients in descending powers of s.
system = ct.tf([omega_n**2], [1, 2*zeta*omega_n, omega_n**2])
# Python ** means a power. poles returns the roots governing the free motion.
poles = ct.poles(system)
# For this stable system, dcgain gives the final output to a unit step.
final_value = float(ct.dcgain(system))
# step_info calculates a unit-step response at the supplied times in seconds.
# RiseTime spans 10% to 90% of the final output. SettlingTime is the time
# after which the output remains within 2% of that value. Overshoot is a %.
time = np.linspace(0, 12, 2401)
measurements = ct.step_info(system, time, SettlingTimeThreshold=0.02,
                            RiseTimeLimits=(0.1, 0.9))
overshoot = 100*np.exp(-np.pi*zeta/np.sqrt(1-zeta**2))
peak_time = np.pi/(omega_n*np.sqrt(1-zeta**2))
# Stability is required to interpret the computed final value.
assert np.all(poles.real < 0)
print("Poles (1/s):", poles)
print(f"Unit-step final output: {final_value:g}")
print(f"Predicted overshoot: {overshoot:.3f}%; peak time: {peak_time:.4f} s")
print(f"Measured overshoot: {measurements['Overshoot']:.3f}%")
print(f"10-90% rise time: {measurements['RiseTime']:.3f} s")
print(f"2% settling time: {measurements['SettlingTime']:.3f} s")
print(f"Envelope settling-time approximation: {4/(zeta*omega_n):.3f} s")
```
The poles are approximately $-0.8\pm1.833j$ s$^{-1}$. The predicted overshoot is 25.383% and the first peak occurs at 1.714 s. Compare the settling time calculated from the response with the 5 s envelope approximation. Their difference reflects the approximation and the response's oscillations.
## MATLAB calculations
This equivalent calculation requires Control System Toolbox. MATLAB execution remains unverified in the Python development environment. MATLAB uses `^` for scalar powers; element-by-element powers of an array use `.^`. Python uses `**` for both scalar and NumPy array powers.
```matlab
zeta = 0.4; omega_n = 2; % Damping ratio; natural frequency in rad/s.
% tf uses polynomial coefficients in descending powers of s.
G = tf(omega_n^2, [1, 2*zeta*omega_n, omega_n^2]);
% pole gives the free-motion roots; dcgain gives the stable unit-step limit.
p = pole(G);
final_value = dcgain(G);
% step gives the output to a unit step at the times supplied in seconds.
time = linspace(0, 12, 2401);
[y, time] = step(G, time);
% stepinfo measures 10-90% rise, permanent entry into the 2% band,
% and overshoot as a percentage of the final output.
measurements = stepinfo(y, time, final_value, ...
    'SettlingTimeThreshold', 0.02, 'RiseTimeLimits', [0.1, 0.9]);
overshoot = 100*exp(-pi*zeta/sqrt(1-zeta^2));
peak_time = pi/(omega_n*sqrt(1-zeta^2));
assert(all(real(p) < 0));
disp('Poles (1/s):'); disp(p);
fprintf('Unit-step final output: %.3f\n', final_value);
fprintf('Predicted overshoot: %.3f%%; peak time: %.4f s\n', overshoot, peak_time);
fprintf('Measured overshoot: %.3f%%\n', measurements.Overshoot);
fprintf('10-90%% rise time: %.3f s\n', measurements.RiseTime);
fprintf('2%% settling time: %.3f s\n', measurements.SettlingTime);
fprintf('Envelope settling approximation: %.3f s\n', 4/(zeta*omega_n));
```
## Further calculations
Repeat the calculation with $\zeta=0.8$ at the same $\omega_n$. Compare the changes in overshoot, peak time, and settling time. Then restore $\zeta=0.4$ and increase $\omega_n$ to 3 rad s$^{-1}$. Which measures change when the damping ratio remains fixed?

For the first-order model, use numerator `[1]` and denominator `[1, a]` with $a=2$ s$^{-1}$. Check that the time constant and final output are both 0.5 in their respective units. Replacing the numerator by `[a]` preserves the pole and gives final output 1. Relate that difference to the normalisation used in the lecture.
