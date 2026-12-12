# Physical models and PID

[All tutorials](../README.md) · [State space and hidden modes](state-space.md)

## What this activity explains

A controller changes a physical plant's response by changing the force applied
to it. This activity follows the mass–spring–damper examples in Lecture 1 and
connects the physical models of Lectures 2–4 to the response measures in
Lectures 5–7. It also prepares the distinction between improving a transient and
removing a constant error that returns in the compensation lectures.

Start with a prediction: if derivative gain increases while proportional gain
stays fixed, should the final displacement change? Then compare the pole
locations, the displacement curves and the measured overshoot. In the supplied
PD example, derivative action changes damping and the transient, while the final
error remains the same as for proportional control.

## Equations and parameters

The force balance, plant and negative-feedback error are

$$
m\ddot q+b\dot q+kq=u,\qquad
P(s)=\frac{1}{ms^2+bs+k},\qquad e=r-q.
$$

Here $q$ is displacement in m, $u$ is force in N, $m$ is mass in kg,
$b$ is viscous damping in N s/m, and $k$ is stiffness in N/m. The ideal
parallel controller is

$$
u=K_pe+K_i\int e\,dt+K_d\dot e,\qquad
C(s)=K_p+\frac{K_i}{s}+K_ds.
$$

The gain units are N/m, N/(m s), and N s/m respectively. With zero initial
conditions and a position-reference input,

$$
T(s)=\frac{Q}{R}
=\frac{K_ds^2+K_ps+K_i}
 {ms^3+(b+K_d)s^2+(k+K_p)s+K_i}.
$$

If $K_i=0$, cancel the common factor $s$ algebraically before interpreting
the characteristic polynomial: the resulting denominator is
$ms^2+(b+K_d)s+k+K_p$. The app retains physical characteristic roots even when
a zero controller makes the reference-to-output transfer function identically
zero. Choose **I**, **D** or **ID** to examine controller terms separately;
inactive gains are zero in the same equations.

For the lecture plant $m=1,\ b=10,\ k=20$, the worked settings are:

| Controller | $K_p$ | $K_i$ | $K_d$ | Final displacement for a 1 m reference |
|---|---:|---:|---:|---:|
| P | 300 | 0 | 0 | $300/320=0.9375$ m |
| PD | 300 | 0 | 10 | $300/320=0.9375$ m |
| PI | 30 | 70 | 0 | 1 m |
| PID | 350 | 300 | 50 | 1 m |

The open-loop comparison is a different experiment: a **1 N force step**, with
final displacement $1/k=0.05$ m. It has no position-reference tracking error.
Do not interpret the difference between these inputs as a gain-free comparison.

### Reading the response measures

- The final value is theoretical: $q_\infty=T(0)$ for a unit reference, after
  confirming internal asymptotic stability. It is not the last plotted sample.
- Rise time is the first interval from 10% to 90% of the system's own final
  displacement, with crossing times interpolated between samples.
- Settling time is the last observed entry into the ±2% band about that final
  displacement. The app also checks a conservative bound on the remaining model
  transient to avoid reporting an early visit to the band as settled.
- Overshoot is the observed peak above the theoretical final displacement,
  expressed as a percentage of that displacement. A short window may miss a
  later peak; the explanatory status records that limitation.
- Signed steady-state error is $e_\infty=1-q_\infty$ in m. Zero-final-value
  responses have no percentage scale for rise, settling or overshoot. Unstable
  or boundary internal modes make the finite performance measures undefined.

## Expected use in the app

Open **Physical models and PID**. Set $m=1,\ b=10,\ k=20$, choose **PD**, and
overlay **P**. Use a 2 s response window. Sweep $K_d$ from 0 to 10 while
keeping $K_p=300$. The final displacement stays at 0.9375 m; overshoot falls
from approximately 40.1% to 15.3%, and 2% settling time falls from approximately
0.772 s to 0.290 s. The exact displayed estimates depend on the sample grid.

![PD response and characteristic roots compared with lecture P control](../assets/pid.png)

The static figure shows the endpoint with $K_d=10$ and the P overlay. In
**Record GIF** mode, capture the initial state with $K_d=0$, move only the
derivative slider to 10, and capture the final state. Choose a playback duration
between 3 and 8 s and create the GIF. Playback duration is separate from the 2 s
physical response axis; labels and changing gain values remain on the export.

![Derivative-gain sweep from P-equivalent PD to the lecture PD setting](../assets/pid.gif)

Next compare PI and PID with their lecture settings, then increase integral gain
at a fixed proportional gain. Integral action can remove a constant error in a
stable loop, but increasing it can also destabilise the loop. Ideal derivative
action can demand an impulse of force at a reference step and amplifies sensor
noise; practical designs use filtering and account for actuator limits. This
linear activity does not simulate saturation, derivative filtering or windup.

## Python: reproduce the four lecture responses

Run this complete example from the repository root in the documented Python
environment. It uses `python-control` for the models and the app's tested
`step_metrics` helper for the same final-value and window conventions. The
matplotlib figure compares four **position-reference** experiments; it does not
overlay the force-input experiment on the same comparison.

```python
import control as ct
import matplotlib.pyplot as plt
import numpy as np
from control_labs.step_metrics import step_metrics

m, b, k = 1.0, 10.0, 20.0
settings = {
    "P": (300.0, 0.0, 0.0),
    "PD": (300.0, 0.0, 10.0),
    "PI": (30.0, 70.0, 0.0),
    "PID": (350.0, 300.0, 50.0),
}
t = np.linspace(0.0, 10.0, 4001)
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
print("controller   final(m)  rise(s)  settle(s)  overshoot(%)  error(m)")
final_values = {}
for name, (kp, ki, kd) in settings.items():
    if ki == 0.0:
        numerator, denominator = [kd, kp], [m, b + kd, k + kp]
    else:
        numerator = [kd, kp, ki]
        denominator = [m, b + kd, k + kp, ki]
    system = ct.tf(numerator, denominator)
    roots = np.roots(denominator)
    response = ct.step_response(system, t)
    y = np.asarray(response.outputs).squeeze()
    metrics = step_metrics(system, t, y, poles=roots)
    final_values[name] = metrics["final_value"]
    assert metrics["status"] == "Asymptotically stable"
    print(f"{name:>10} {metrics['final_value']:10.4f} "
          f"{metrics['rise_time']:8.4f} {metrics['settling_time']:10.4f} "
          f"{metrics['overshoot']:13.3f} {metrics['steady_state_error']:9.4f}")
    axes[0].plot(t, y, label=name)
    axes[1].scatter(roots.real, roots.imag, marker="x", label=name)
assert np.isclose(final_values["P"], 0.9375)
assert np.isclose(final_values["PD"], 0.9375)
assert np.isclose(final_values["PI"], 1.0)
assert np.isclose(final_values["PID"], 1.0)
plant = ct.tf([1.0], [m, b, k])
print("Open-loop final displacement for a 1 N force:", ct.dcgain(plant), "m")
assert np.isclose(ct.dcgain(plant), 0.05)
axes[0].axhline(1.0, color="gray", linestyle="--", label="1 m reference")
axes[0].set(xlim=(0, 2), xlabel="Time (s)", ylabel="Displacement q (m)",
            title="Lecture controllers: 1 m reference, initial rest")
axes[1].axvline(0, color="gray", linewidth=0.8)
axes[1].axhline(0, color="gray", linewidth=0.8)
axes[1].set(xlabel="Real part (s⁻¹)", ylabel="Imaginary part (rad/s)",
            title="Complete characteristic roots")
for ax in axes:
    ax.grid(True, alpha=0.3)
    ax.legend()
fig.tight_layout()
plt.show()
```

The printed final errors are 0.0625 m for P and PD, and zero for PI and PID.
The plotted poles alone do not determine the whole transient: the controller
zeros also affect the displacement response.

## MATLAB equivalent

This complete example requires **Control System Toolbox**. It has not been run
in this Python cloud environment. The transfer functions and reference inputs
match the Python example. `stepinfo` is supplied the theoretical final value
explicitly; its settling estimate does not apply the app's conservative
remaining-transient check, so short-window statuses and peak estimates can differ.

```matlab
clear; close all;
m = 1; b = 10; k = 20;
names = {'P', 'PD', 'PI', 'PID'};
gains = [300 0 0; 300 0 10; 30 70 0; 350 300 50];
t = linspace(0, 10, 4001)';
figure;
subplot(1,2,1); hold on; grid on;
subplot(1,2,2); hold on; grid on;
fprintf('controller final(m) rise(s) settle(s) overshoot(%%) error(m)\n');
finalValues = zeros(1,4);
for j = 1:4
    Kp = gains(j,1); Ki = gains(j,2); Kd = gains(j,3);
    if Ki == 0
        num = [Kd Kp]; den = [m b+Kd k+Kp];
    else
        num = [Kd Kp Ki]; den = [m b+Kd k+Kp Ki];
    end
    T = tf(num, den);
    y = step(T, t);
    yfinal = dcgain(T);
    info = stepinfo(y, t, yfinal, 'RiseTimeLimits', [0.1 0.9], ...
                    'SettlingTimeThreshold', 0.02);
    finalValues(j) = yfinal;
    fprintf('%s %.4f %.4f %.4f %.3f %.4f\n', names{j}, yfinal, ...
            info.RiseTime, info.SettlingTime, info.Overshoot, 1-yfinal);
    subplot(1,2,1); plot(t, y, 'DisplayName', names{j});
    p = roots(den);
    subplot(1,2,2); plot(real(p), imag(p), 'x', 'DisplayName', names{j});
end
assert(max(abs(finalValues - [0.9375 0.9375 1 1])) < 1e-10);
P = tf(1, [m b k]);
fprintf('Open-loop final displacement for a 1 N force: %.4f m\n', dcgain(P));
subplot(1,2,1); yline(1, '--', '1 m reference'); xlim([0 2]);
xlabel('Time (s)'); ylabel('Displacement q (m)'); legend('show');
title('Lecture controllers: 1 m reference, initial rest');
subplot(1,2,2); xline(0); yline(0);
xlabel('Real part (1/s)'); ylabel('Imaginary part (rad/s)'); legend('show');
title('Complete characteristic roots');
```
