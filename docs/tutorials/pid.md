# Physical models and PID

[All tutorials](../README.md) · [State space and hidden modes](state-space.md)

## What this activity explains

The engineering problem is to move a mass to a commanded position, reject
constant loads, and control the transient without demanding impractical force or
amplifying sensor noise. The activity connects the physical models of Lectures
1–4 with damping, steady-state error and response measures in Lectures 5–7.
It also prepares the PI, lead and lag design ideas in Lectures 9 and 14–16.

The letters P, I and D identify mathematical actions, not three independent
promises of better performance. Examine each term alone and then the combinations:
which ones can sustain the force needed to hold a stretched spring, which ones
change damping, and which ones react strongly to a sudden command or noisy sensor?
All seven combinations below use the same plant and a 1 m position-reference step.

## Equations and the seven controller combinations

The mass–spring–damper force balance and ideal parallel controller are

$$
m\ddot q+b\dot q+kq=u,\qquad
P(s)=\frac{1}{ms^2+bs+k},\qquad e=r-q,
$$

$$
u=K_pe+K_i\int e\,dt+K_d\dot e,\qquad
C(s)=K_p+\frac{K_i}{s}+K_ds.
$$

Here $q$ and $r$ are in m, $u$ is in N, $m$ is in kg, $b$ is in N s/m,
and $k$ is in N/m. Consequently $K_p$, $K_i$ and $K_d$ have units N/m,
N/(m s), and N s/m. A controller family's absent terms are zero:

| Family | Controller $C(s)$ | Question to answer |
|---|---|---|
| P | $K_p$ | How much constant error is needed to supply the holding force? |
| I | $K_i/s$ | Can accumulated error remove the offset without excessive oscillation? |
| D | $K_ds$ | What happens after the initial reaction to a constant command ends? |
| PI | $K_p+K_i/s$ | Can proportional action shape the transient while integral action supplies the final force? |
| PD | $K_p+K_ds$ | Can damping improve while the same constant tracking error remains? |
| ID | $K_i/s+K_ds$ | Does less overshoot necessarily mean shorter settling? |
| PID | $K_p+K_i/s+K_ds$ | Can integral accuracy and a useful transient coexist at acceptable effort and noise? |

With negative unity feedback and zero initial conditions,

$$
T(s)=\frac{Q}{R}
=\frac{K_ds^2+K_ps+K_i}
 {ms^3+(b+K_d)s^2+(k+K_p)s+K_i}.
$$

When $K_i=0$, cancel the common factor $s$ algebraically: the denominator is
$ms^2+(b+K_d)s+k+K_p$. The app retains the physical characteristic roots even
if a zero controller makes the reference-to-output transfer identically zero.
For positive coefficients with integral action, the cubic stability condition is

$$
(b+K_d)(k+K_p)>mK_i.
$$

For the lecture plant $m=1,\ b=10,\ k=20$, I-only control therefore requires
$0<K_i<200$. Integral gain is not a free accuracy improvement beyond this limit.

At a 1 m constant reference, the spring requires a final force of 20 N. In this
ideal model, stable I, PI, ID and PID control can retain that force with zero
error. P and PD require $q_\infty=K_p/(k+K_p)$ and
$e_\infty=k/(k+K_p)$; derivative action vanishes at equilibrium, so finite-$K_p$
PD cannot remove this offset. D-only control returns to $q_\infty=0$ and
$e_\infty=1$ m after its transient. Actuator saturation, leakage, unknown sensor
bias and unmodelled disturbances can invalidate an ideal zero-error prediction.

## An engineering investigation

First specify what is regulated: motor current, shaft speed and load position
are different variables and usually different loops. Define acceptable tracking
error, overshoot, settling time, disturbance recovery, peak force/current and
noise. A displacement curve alone cannot establish that an actuator is adequate.

Identify and scale the plant next. Confirm the sign of feedback and the sensor
and actuator calibrations. For this example, verify that the actuator can supply
at least the 20 N equilibrium force for a 1 m command, with additional capacity
for the transient. Real travel limits may make a smaller command appropriate.

Use the P experiment to establish a baseline. If constant error is unacceptable,
add integral action and recheck poles, response and actuator limits. Add filtered
derivative action when the available measurement and a damping requirement
justify it. Change one gain at a time, retain the other settings, and record
whether the requirement improved or another requirement became worse. The
following sweeps are controlled experiments, not universal tuning rules.

### Reproducible parameter sets

Every row fixes $m=1,\ b=10,\ k=20$, uses initial rest, and changes only the
indicated gain. The other listed gains stay fixed. Still images show the final
endpoint. **Every GIF plays for 8 s**; the physical-window column gives the
separate response time axis on each frame. The parameter sweep is the animation: it is not
a slow-motion simulation of the response time axis.

| Experiment | Fixed gains | Gain sweep | Physical window | Final still |
|---|---|---|---|---|
| P | $K_i=K_d=0$ | $K_p:20\to300$ | 0–1 s | [P](../assets/pid-p.png) |
| I | $K_p=K_d=0$ | $K_i:10\to100$ | 0–12 s | [I](../assets/pid-i.png) |
| D | $K_p=K_i=0$ | $K_d:5\to50$ | 0–20 s, with a 0–1 s inset | [D](../assets/pid-d.png) |
| PI | $K_p=30,\ K_d=0$ | $K_i:10\to70$ | 0–20 s | [PI](../assets/pid-pi.png) |
| PD | $K_p=300,\ K_i=0$ | $K_d:0\to10$ | 0–1 s | [PD](../assets/pid.png) |
| ID | $K_p=0,\ K_i=70$ | $K_d:0\to30$ | 0–20 s | [ID](../assets/pid-id.png) |
| PID | $K_p=350,\ K_i=300$ | $K_d:0\to50$ | 0–2 s | [PID](../assets/pid-pid.png) |

All these sweeps remain internally stable. Long windows for the integral
experiments expose their slow tails. The PID starting point needs more than 1 s
to settle, so its 2 s window preserves that tail instead of hiding it.

### P: accuracy, speed and oscillation

Increasing $K_p$ reduces final error from 0.5 m to 0.0625 m and shortens rise,
but increases observed overshoot from about 1.7% to 40.1%. The final error remains
nonzero. Ask whether the improvement in accuracy is worth the peak displacement
and greater initial force demand. A gain increase alone does not meet a strict
zero-error requirement for this plant.

![Proportional-gain sweep: smaller final error and stronger oscillation](../assets/pid-p.gif)

### I: holding force from accumulated error

The final error is zero at both endpoints. Increasing $K_i$ from 10 to 100
shortens rise from about 3.26 s to 0.378 s, but increases overshoot from zero to
about 58.3%; settling changes from about 5.93 s to 7.86 s. The response becomes
faster initially and takes longer to settle. Check the stability inequality and
whether a real actuator would saturate while the integrator accumulates error.

![Integral-gain sweep: zero final error with an increasing oscillation cost](../assets/pid-i.gif)

### D: a transient reaction does not hold the position

Increasing $K_d$ makes the transient pulse larger, but the displacement returns
towards zero. Both endpoints have a 1 m final tracking error. Percentage rise,
settling and overshoot relative to a zero final displacement are undefined;
these are not zero-valued performance successes. The ideal derivative on a
reference step requests an impulse of force, which real hardware cannot supply.
The labelled **Initial 1 s (same data)** inset reveals the fast pulse; the main
20 s axis retains its slow return towards zero. Both views show the same
numerical response at different time scales.

![Derivative-only sweep: a displacement pulse followed by a return towards zero](../assets/pid-d.gif)

### PI: removing error without a derivative channel

At fixed $K_p=30$, increasing $K_i$ from 10 to 70 reduces the slow integral tail:
settling changes from about 14.25 s to 0.618 s, with approximately 1.26% overshoot
at the final endpoint. Both final errors are zero. A 1 s chart of the initial
setting would hide most of the error removal. Test the actual disturbance and
actuator constraints before accepting a tuning based on this reference step.

![PI integral-gain sweep: the slow error-removal tail becomes shorter](../assets/pid-pi.gif)

### PD: damping improves, the offset remains

The endpoint has the lecture settings $K_p=300,\ K_d=10$. Relative to the P
baseline, overshoot falls from about 40.1% to 15.3%, and 2% settling falls from
about 0.772 s to 0.290 s. Both final displacements are 0.9375 m. The static
figure includes the P comparison; the animation changes only derivative gain.

![Lecture PD response and characteristic roots with the P comparison](../assets/pid.png)

![PD derivative-gain sweep: less overshoot with unchanged final error](../assets/pid.gif)

### ID: damping and settling need separate checks

At $K_i=70$, increasing $K_d$ from 0 to 30 reduces overshoot from about 43.1% to
19.5%, while settling becomes longer: about 5.08 s to 12.85 s. The final error
remains zero. This example is a useful counterexample to treating derivative gain
as an automatic speed improvement; inspect the complete pole and zero movement.

![ID derivative-gain sweep: reduced overshoot but a longer settling tail](../assets/pid-id.gif)

### PID: combine accuracy with transient requirements

At fixed $K_p=350,\ K_i=300$, increasing $K_d$ from 0 to 50 changes overshoot
from about 41.2% to no overshoot observed in the window. Settling changes from
about 1.07 s to 0.831 s, with zero final error at both endpoints. The final gains
are the lecture PID example. A real design still needs checks on force/current,
reference-step kick, measurement noise and robustness to plant changes.

![PID derivative-gain sweep: zero final error with a changed transient](../assets/pid-pid.gif)

### What counts as acceptance?

Compare a candidate with explicit limits on final error, peak displacement,
settling, allowed force/current and noise. Check stability independently of an
attractive finite-window curve, and repeat under plausible changes in mass,
friction and load. Retain the model assumptions, gain settings and baseline
alongside each comparison so that the result can be reproduced. A step-response GIF is evidence about the
ideal model, not an actuator-effort or noise test.

Final value is theoretical $q_\infty=T(0)$ after checking internal stability.
Rise uses the first 10–90% interval of that final displacement. Settling uses the
last observed entry into its ±2% band plus a conservative remaining-transient
check. Overshoot is the observed peak relative to the theoretical final value;
a short window may miss a later peak. Signed final error is
$e_\infty=1-q_\infty$. The app distinguishes unobserved, unconfirmed and undefined
measures. The approximate values above depend on the sample grid.

## What the knobs mean in hardware

The app gains describe a force controller using displacement error. Component
values initially describe an electronic voltage controller, so a potentiometer
setting cannot be equated directly with an app gain without calibration.

| Function | A practical implementation or knob | What must also be checked |
|---|---|---|
| P | An op-amp resistor ratio, approximately $R_f/R_{in}$; a potentiometer can adjust the ratio. | An inverting stage contributes a minus sign. The complete loop must still be negative feedback; check voltage range, bandwidth and calibration. |
| I | A capacitor in the feedback of an integrator gives approximately $1/(R_iC_is)$; change $R_i$ or $C_i$ to change integral action. | Leakage can bound drift but gives finite DC gain. Reset discharges the state; anti-windup instead limits or corrects accumulation during actuator saturation. |
| D | A filtered differentiator or RC high-pass path implements $K_ds/(1+T_fs)$. In a simple inverting circuit, $K_d$ scales as $R_fC_i$ and $T_f$ as $R_iC_i$. | Gain and filter time constant both matter. Finite high-frequency gain limits noise amplification; ideal differentiation is not a realizable wideband specification. |
| PI, PD, ID, PID | Sum the required analog paths, or compute proportional, accumulated integral and filtered derivative terms in an MCU or PLC. | Sample interval, quantization, integral-state limits, sign, output saturation and derivative filtering must match the intended physical design. |
| Sensor and actuator | A position potentiometer or encoder measures position; a driver may regulate motor current, speed or position. | Map counts/volts to m and the command to force or torque. PWM duty usually commands average voltage, not force directly; current, back-EMF and gearing affect the mapping. |

For a simple calibrated voltage system, sensor sensitivity $S_q$ in V/m and an
actuator gain $A_f$ in N/V give $C_{physical}=A_fS_qC_{electronic}$. A motor
system may need an inner current loop before a force-gain approximation is useful.
Sensing position, regulating speed, and regulating current are distinct jobs.

Derivative on the measured position can avoid the reference-step derivative
kick, but it changes the reference response: with
$u=K_pe+K_i\int e\,dt-K_d\dot q$, the numerator becomes $K_ps+K_i$ while the
same characteristic denominator retains the derivative term. Its response will
therefore differ from the app's ideal derivative-on-error experiment.

### Why PI is common, and when it may cost less

PI is often sufficient when constant-error removal is needed and the plant's
transient can meet its requirements without a derivative channel. In analog
hardware, omitting that channel can remove components and filtering work. In
practice, sensing, noise handling, commissioning and validation may dominate
the cost difference. In an MCU or PLC, the extra arithmetic for derivative action
is usually a negligible part of product cost; PI is not automatically cheaper.
Use PID when the measured improvement is worth the additional filtering and
tuning burden, rather than assuming that more controller terms are better.

## Python: reproduce all seven controller combinations

Run this complete example from the repository root in the documented Python
environment. It uses `python-control` for the models and the app's tested
`step_metrics` helper for the same final-value and window conventions. The three
gains are independent columns in each setting; zero values remove absent terms.
The inputs are all 1 m position references, not force inputs. Compare families
at the given presets, then change one gain at a time to isolate its effect.

The full 20 s response retains the I and ID tails. A separate 1 s close-up shows
the fast initial changes without replacing the long view. D-only percentage
measures have no nonzero final scale, so they print as **Undefined**.

```python
import control as ct
import matplotlib.pyplot as plt
import numpy as np
from control_labs.step_metrics import step_metrics

m, b, k = 1.0, 10.0, 20.0
# Independent columns: Kp, Ki, Kd. These include the app's I, D and ID presets.
settings = {
    "P": (300.0, 0.0, 0.0),
    "I": (0.0, 70.0, 0.0),
    "D": (0.0, 0.0, 10.0),
    "PI": (30.0, 70.0, 0.0),
    "PD": (300.0, 0.0, 10.0),
    "ID": (0.0, 70.0, 10.0),
    "PID": (350.0, 300.0, 50.0),
}
t = np.linspace(0.0, 20.0, 8001)
fig, axes = plt.subplots(1, 3, figsize=(16, 4))
print("controller   final(m)    rise(s)  settle(s)  overshoot(%)  error(m)")
results = {}

def number(value):
    return "Undefined" if value is None else f"{value:.4f}"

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
    results[name] = metrics
    assert metrics["status"] == "Asymptotically stable"
    values = [number(metrics[key]) for key in
              ("final_value", "rise_time", "settling_time", "overshoot", "steady_state_error")]
    print(f"{name:>10} " + " ".join(f"{value:>11}" for value in values))
    axes[0].plot(t, y, label=name)
    axes[1].plot(t, y, label=name)
    axes[2].scatter(roots.real, roots.imag, marker="x", label=name)
for name in ("P", "PD"):
    assert np.isclose(results[name]["final_value"], 0.9375)
    assert np.isclose(results[name]["steady_state_error"], 0.0625)
for name in ("I", "PI", "ID", "PID"):
    assert np.isclose(results[name]["final_value"], 1.0)
    assert np.isclose(results[name]["steady_state_error"], 0.0)
assert results["D"]["final_value"] == 0.0
assert results["D"]["steady_state_error"] == 1.0
assert all(results["D"][key] is None for key in ("rise_time", "settling_time", "overshoot"))
plant = ct.tf([1.0], [m, b, k])
print("Open-loop final displacement for a 1 N force:", ct.dcgain(plant), "m")
assert np.isclose(ct.dcgain(plant), 0.05)
for ax, limits, title in zip(axes[:2], [(0, 20), (0, 1)],
                             ["Full response: slow tails retained", "Initial 1 s: same response data"]):
    ax.axhline(1.0, color="gray", linestyle="--", label="1 m reference")
    ax.set(xlim=limits, xlabel="Time (s)", ylabel="Displacement q (m)", title=title)
axes[2].axvline(0, color="gray", linewidth=0.8)
axes[2].axhline(0, color="gray", linewidth=0.8)
axes[2].set(xlabel="Real part (s⁻¹)", ylabel="Imaginary part (rad/s)",
            title="Complete characteristic roots")
for ax in axes:
    ax.grid(True, alpha=0.3)
    ax.legend()
fig.tight_layout()
plt.show()
```

The final errors are 0.0625 m for P and PD, zero for I, PI, ID and PID, and
1 m for D. The D transient is visible even though its final displacement is
zero. Its percentage-based measures are undefined rather than successful zero
rise, zero settling or zero overshoot.

## MATLAB equivalent

This complete example requires **Control System Toolbox**. It has not been run
in this Python cloud environment. `stepinfo` receives the theoretical final value
explicitly for nonzero-final responses; D-only bypasses it and prints **NaN** for
undefined percentage-based measures. MATLAB's settling estimate does not apply
the app's conservative remaining-transient check, so short-window statuses and
peak estimates can differ. Both response panels retain the same data.

```matlab
clear; close all;
m = 1; b = 10; k = 20;
names = {'P', 'I', 'D', 'PI', 'PD', 'ID', 'PID'};
% Independent columns are Kp, Ki, Kd; absent controller terms are zero.
gains = [300 0 0; 0 70 0; 0 0 10; 30 70 0; 300 0 10; 0 70 10; 350 300 50];
t = linspace(0, 20, 8001)';
figure;
for panel = 1:3
    subplot(1,3,panel); hold on; grid on;
end
fprintf('controller final(m) rise(s) settle(s) overshoot(%%) error(m)\n');
finalValues = zeros(1,7);
for j = 1:7
    Kp = gains(j,1); Ki = gains(j,2); Kd = gains(j,3);
    if Ki == 0
        num = [Kd Kp]; den = [m b+Kd k+Kp];
    else
        num = [Kd Kp Ki]; den = [m b+Kd k+Kp Ki];
    end
    T = tf(num, den);
    y = step(T, t);
    yfinal = dcgain(T);
    if abs(yfinal) < 1e-12
        rise = NaN; settling = NaN; overshoot = NaN; % Undefined, not zero.
    else
        info = stepinfo(y, t, yfinal, 'RiseTimeLimits', [0.1 0.9], ...
                        'SettlingTimeThreshold', 0.02);
        rise = info.RiseTime; settling = info.SettlingTime; overshoot = info.Overshoot;
    end
    finalValues(j) = yfinal;
    fprintf('%s %.4f %.4f %.4f %.3f %.4f\n', names{j}, yfinal, ...
            rise, settling, overshoot, 1-yfinal);
    subplot(1,3,1); plot(t, y, 'DisplayName', names{j});
    subplot(1,3,2); plot(t, y, 'DisplayName', names{j});
    p = roots(den);
    subplot(1,3,3); plot(real(p), imag(p), 'x', 'DisplayName', names{j});
end
assert(max(abs(finalValues - [0.9375 1 0 1 0.9375 1 1])) < 1e-10);
assert(abs((1-finalValues(3)) - 1) < 1e-10); % D-only final error is 1 m.
fprintf('D-only rise, settling and overshoot are undefined (shown as NaN).\n');
P = tf(1, [m b k]);
fprintf('Open-loop final displacement for a 1 N force: %.4f m\n', dcgain(P));
for panel = 1:2
    subplot(1,3,panel); yline(1, '--', '1 m reference');
    xlabel('Time (s)'); ylabel('Displacement q (m)'); legend('show');
end
subplot(1,3,1); xlim([0 20]); title('Full response: slow tails retained');
subplot(1,3,2); xlim([0 1]); title('Initial 1 s: same response data');
subplot(1,3,3); xline(0); yline(0);
xlabel('Real part (1/s)'); ylabel('Imaginary part (rad/s)'); legend('show');
title('Complete characteristic roots');
```
