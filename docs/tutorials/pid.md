# Physical models and PID
[All tutorials](../README.md) · [State space and hidden modes](state-space.md)
## The engineering problem
A mass attached to a spring and damper is required to follow a position command. A **sensor** measures the position and converts it to a signal for the controller. An **actuator** is the physical device that applies the commanded force, such as a motor and transmission. The controller uses the measured position and the reference to calculate that force. Its design must meet requirements on tracking error, motion, force capacity and measurement noise.

The activity connects the physical models of Lectures 1–4 with the damping and response measures in Lectures 5–7, and the compensation methods in Lectures 9 and 14–16. P, I and D are mathematical actions whose effects depend on the plant and the other gains. The seven experiments below use one plant and one reference step so that their effects can be compared quantitatively.
## Equations and controller parameters
The force balance, plant transfer function and error are
<!-- -->
$$
m\ddot q+b\dot q+kq=u,\qquad
P(s)=\frac{1}{ms^2+bs+k},\qquad e=r-q.
$$
<!-- -->
Here $q$ and $r$ are displacement and reference in m, $u$ is force in N, $m$ is mass in kg, $b$ is viscous damping in N s/m, and $k$ is stiffness in N/m. The ideal parallel controller has three independently adjustable gains:
<!-- -->
$$
u=K_pe+K_i\int e\thinspace dt+K_d\dot e,\qquad
C(s)=K_p+\frac{K_i}{s}+K_ds.
$$
<!-- -->
$K_p$ multiplies the current error, $K_i$ multiplies its accumulated integral, and $K_d$ multiplies its rate of change. Their units are N/m, N/(m s), and N s/m. A controller family's absent terms have zero gain.

| Family | Controller $C(s)$ | Engineering question |
|---|---|---|
| P | $K_p$ | How much constant error supplies the required holding force? |
| I | $K_i/s$ | How does the accumulated error affect accuracy and oscillation? |
| D | $K_ds$ | How does the response evolve after the initial command change? |
| PI | $K_p+K_i/s$ | How can proportional action and integral accuracy be combined? |
| PD | $K_p+K_ds$ | How does damping change at the same proportional gain? |
| ID | $K_i/s+K_ds$ | How do overshoot and settling respond to derivative gain? |
| PID | $K_p+K_i/s+K_ds$ | Which gains satisfy accuracy, transient and effort requirements together? |

For negative unity feedback and zero initial conditions,
<!-- -->
$$
T(s)=\frac{Q(s)}{R(s)}=\frac{C(s)P(s)}{1+C(s)P(s)}
=\frac{K_ds^2+K_ps+K_i}
 {ms^3+(b+K_d)s^2+(k+K_p)s+K_i}.
$$
<!-- -->
For $K_i=0$, cancelling the common factor $s$ gives the denominator $ms^2+(b+K_d)s+k+K_p$. The app retains the physical characteristic roots when a zero controller removes the reference-to-output response. With integral action and positive coefficients, the cubic Routh condition is
<!-- -->
$$
(b+K_d)(k+K_p)>mK_i.
$$
<!-- -->
For the lecture plant $m=1,\ b=10,\ k=20$, I-only control is stable for $0<K_i<200$. At a 1 m reference the spring requires a final force of 20 N. Stable I, PI, ID and PID control can retain this force with zero ideal tracking error. P and PD have $q_\infty=K_p/(k+K_p)$ and $e_\infty=k/(k+K_p)$. D-only control returns to $q_\infty=0$ with a final tracking error of 1 m. These predictions assume the stated linear model, correctly calibrated feedback and sufficient actuator capacity.
## Response measures
Let $q_0=q(0^-)$ be the output before the step, $q_\infty$ its theoretical final value, and $\Delta q=q_\infty-q_0$ its total change. All experiments here start from rest with $q_0=0$. For an internally asymptotically stable unit-step model, $q_\infty=T(0)$.

The 10–90% rise time is
<!-- -->
$$
q_{10}=q_0+0.1\Delta q,\qquad q_{90}=q_0+0.9\Delta q,
\qquad t_r=t_{90}-t_{10},
$$
<!-- -->
where $t_{10}$ and $t_{90}$ are the first threshold crossings in the direction of the response change. The app interpolates these crossings between samples. For a tolerance $\varepsilon$, settling time is the earliest time after which
<!-- -->
$$
|q(t)-q_\infty|\leq\varepsilon|\Delta q|
\quad\text{for all subsequent }t.
$$
<!-- -->
A 2% criterion uses $\varepsilon=0.02$; a 5% criterion uses 0.05. The displayed window supplies finite evidence for this requirement. **Not reached** records an unobserved threshold or band condition. **Not confirmed** records insufficient evidence that the response will remain in the band. The app supplements the observed samples with a conservative bound on the remaining model transient.

Overshoot is the peak excursion beyond the final value, expressed as a percentage of $|\Delta q|$. The observed peak may increase when the time window is extended. Final tracking error is measured separately from the command: $e_\infty=r_\infty-q_\infty$. Unstable or boundary internal modes make the finite performance measures undefined.

For D-only control, $q_0=q_\infty=0$ makes the percentage scale zero. Percentage rise, settling and overshoot are therefore undefined. An engineering decay criterion can still use an absolute tolerance, such as a displacement remaining within 0.005 m of zero after the pulse.
## Engineering experiments
Begin with explicit limits on final error, peak displacement, settling time, force or current, and noise. Establish a P-controlled baseline, introduce integral action to address a constant error, and evaluate filtered derivative action when the motion requires additional damping. Change one parameter at a time and record its effects on every requirement. Retain the model assumptions, gain settings and baseline alongside each comparison so that the result can be reproduced. Force, saturation, measurement-noise and load-variation tests complete the assessment of a physical implementation.
### Reproducible parameter sets
Each row fixes $m=1,\ b=10,\ k=20$ and initial rest. The reference is a 1 m position step. The other listed gains remain fixed throughout the gain sweep. **Every GIF plays for 8 s.** Each frame shows a step response on the physical time axis given in the table. A final still provides the endpoint values.

| Experiment | Fixed gains | Gain sweep | Physical window | Final still |
|---|---|---|---|---|
| P | $K_i=K_d=0$ | $K_p:20\to300$ | 0–1 s | [P](../assets/pid-p.png) |
| I | $K_p=K_d=0$ | $K_i:10\to100$ | 0–8 s | [I](../assets/pid-i.png) |
| D | $K_p=K_i=0$ | $K_d:5\to50$ | 0–10 s, with a 0–1 s inset | [D](../assets/pid-d.png) |
| PI | $K_p=30,\ K_d=0$ | $K_i:10\to70$ | 0–12 s | [PI](../assets/pid-pi.png) |
| PD | $K_p=300,\ K_i=0$ | $K_d:0\to10$ | 0–1 s | [PD](../assets/pid.png) |
| ID | $K_p=0,\ K_i=70$ | $K_d:0\to30$ | 0–12 s | [ID](../assets/pid-id.png) |
| PID | $K_p=350,\ K_i=300$ | $K_d:0\to50$ | 0–1 s | [PID](../assets/pid-pid.png) |

All seven sweeps remain internally stable. A visible window can end before a settling condition has been reached or confirmed; the readout preserves that limitation. The theoretical final error remains available for stable models.
### P: accuracy, speed and oscillation
Increasing $K_p$ reduces final error from 0.5 m to 0.0625 m and shortens rise. Observed overshoot increases from about 1.7% to 40.1%. Evaluate these changes against the permitted peak displacement and the actuator's initial force demand. The final-error requirement determines whether proportional control is sufficient.

![Proportional-gain sweep: final error, rise and oscillation](../assets/pid-p.gif)
### I: holding force from accumulated error
Both endpoints have zero ideal final error. Increasing $K_i$ from 10 to 100 shortens rise from about 3.26 s to 0.378 s and increases overshoot from zero to about 58.3%. The 8 s view shows the oscillation and decay. A settling readout of **Not confirmed** keeps the remaining band requirement explicit. Compare the stability inequality and the force available while integral action accumulates.

![Integral-gain sweep: accumulated error and oscillation](../assets/pid-i.gif)
### D: the transient pulse and its decay
Increasing $K_d$ produces a larger transient pulse followed by decay towards zero. The final tracking error is 1 m at both endpoints. The labelled **Initial 1 s (same data)** inset resolves the fast pulse, and the main 10 s axis shows its subsequent decay. Ideal differentiation of a reference step requires an impulse of force; a physical derivative channel uses a finite bandwidth.

![Derivative-only sweep: displacement pulse and subsequent decay](../assets/pid-d.gif)
### PI: proportional response and integral accuracy
At $K_p=30$, increasing $K_i$ from 10 to 70 changes the slow error-removal tail. Both final errors are zero; the final setting has approximately 1.26% overshoot. The 12 s physical view can end before the initial setting meets its settling criterion. **Not reached** and **Not confirmed** identify the available evidence. Use the final-error and transient requirements together to select integral gain.

![PI integral-gain sweep: response and error-removal tail](../assets/pid-pi.gif)
### PD: damping at fixed proportional gain
The final setting is the lecture example $K_p=300,\ K_d=10$. Overshoot falls from about 40.1% to 15.3%, and observed 2% settling falls from about 0.772 s to 0.290 s. Both final displacements are 0.9375 m. The still includes the P baseline.

![Lecture PD response and characteristic roots with the P comparison](../assets/pid.png)

![PD derivative-gain sweep: damping and final error](../assets/pid.gif)
### ID: evaluate overshoot and settling separately
At $K_i=70$, increasing $K_d$ from 0 to 30 reduces overshoot from about 43.1% to 19.5% and changes the slow tail. The final error remains zero. Inspect the complete pole and zero movement and the 12 s response. Settling can remain **Not reached** or **Not confirmed** within this view, including a setting with reduced overshoot.

![ID derivative-gain sweep: overshoot and slow decay](../assets/pid-id.gif)
### PID: combine accuracy and transient requirements
At $K_p=350,\ K_i=300$, increasing $K_d$ from 0 to 50 changes the observed overshoot from about 41.2% to zero in the displayed window. Both endpoints have zero ideal final error. The 1 s physical view describes the early response; the settling readout states whether the band criterion is reached and confirmed within that view. The final gains reproduce the lecture PID example.

![PID derivative-gain sweep: accuracy and early transient](../assets/pid-pid.gif)
## Selecting and tuning the controller
Choose a controller family from the physical requirements and the available measurement. The following examples illustrate design choices and their implementation costs.

| Family | Example engineering problem | Parameters and implementation tradeoffs |
|---|---|---|
| P | Position or voltage regulation with a specified finite steady-state error. | One proportional gain or resistor ratio provides a simple baseline. Increasing gain changes force demand, noise sensitivity and resonance. |
| PI | Current, speed, voltage or temperature regulation requiring constant-error removal. | Proportional and integral gains add an accumulated state. Output limits, reset and anti-windup affect disturbance recovery and commissioning effort. |
| Filtered PD | Position regulation with a damping requirement and an acceptable final offset. | Proportional and derivative gains plus a filter time constant require a useful position or velocity measurement. Sensor resolution and noise influence the filter and achievable response. |
| Filtered PID | Motion or process regulation requiring both constant-reference accuracy and a shaped transient. | Three gains, derivative filtering and integral-state handling require coordinated tuning. Hardware channels, sensing and validation determine the implementation effort; digital arithmetic is usually a small part of its cost. |
### Analytical tuning for this plant
Use the characteristic polynomial and the Routh inequality to establish a stable region. Within it, compare response measures, force capacity and sensitivity to changes in $m$, $b$ and $k$. A 1 m reference needs a 20 N equilibrium force for the lecture spring. The actuator's transient capacity and travel range determine which candidate responses are physically achievable. A smaller command can be used with the same linear model when the mechanism has a smaller travel range.
### Ziegler–Nichols ultimate-gain method
For a compatible plant, the classical procedure sets integral and derivative action to zero, increases proportional gain to the onset of sustained oscillation, and records the **ultimate gain** $K_u$ and oscillation period $P_u$. The classical starting settings in the ideal form $C(s)=K_p(1+1/(T_i s)+T_d s)$ are:

| Controller | $K_p$ | $T_i$ | $T_d$ |
|---|---|---|---|
| P | $0.5K_u$ | — | — |
| PI | $0.45K_u$ | $P_u/1.2$ | — |
| PID | $0.6K_u$ | $P_u/2$ | $P_u/8$ |

Convert to parallel gains using $K_i=K_p/T_i$ and $K_d=K_pT_d$. These settings require subsequent performance and robustness assessment. Hardware experiments must respect permitted oscillation amplitude, travel, force and current; a compatible validated simulation can establish the procedure.

For this mass–spring–damper plant with $b>0$, proportional control gives $ms^2+bs+k+K_p$. It remains stable for every finite positive $K_p$; its complex poles have real part $-b/(2m)$. **This exact model has no finite ultimate gain.** Use the analytical and performance-based method above for its tuning.

A companion exercise uses the [root-locus example](root-locus.md) $G(s)=1/[s(s+1)(s+2)]$. Its boundary occurs at $K_u=6$ with poles $\pm j\sqrt2$, so $P_u=2\pi/\sqrt2\approx4.443$ s. The table gives proportional gains 3, 2.7 and 3.6 for P, PI and PID respectively. Calculate the corresponding parallel gains and assess the complete compensated loops. The historical rule is from J. G. Ziegler and N. B. Nichols, “Optimum Settings for Automatic Controllers,” *Transactions of the ASME*, 64 (1942), 759–768.
## Implementing and adjusting the controller
An **input measurement** is the reported current, speed, temperature, voltage or position used in feedback. A sensor converts that physical quantity to volts, counts or digital units. An actuator applies the controller output to the plant: examples include a motor producing torque, a heater supplying thermal power, and a power converter applying voltage or current.

The adjustable parameters are physical gain ratios, resistance and capacitance values, or stored digital values for $K_p$, $K_i$, $K_d$, derivative filter time $T_f$, sample interval $T_s$ and output limits. These determine how the controller processes error and commands the actuator.

| Function | Example adjustment parameters | Example regulated quantity |
|---|---|---|
| P | An op-amp ratio $R_f/R_{in}$: 100 kΩ and 10 kΩ give electronic gain magnitude 10. A variable resistor adjusts the ratio; an inverting stage contributes its sign. | Converter output voltage or mechanical position. |
| I | An integrator with $R_i=100$ kΩ and $C_i=1$ µF has gain magnitude $1/(R_iC_i)=10$ s⁻¹. Changing either component changes integral action. | Motor speed or temperature with a constant load. |
| Filtered D | A practical differentiator has $K_ds/(1+T_fs)$. An inverting RC example with $R_f=100$ kΩ, $C_i=100$ nF and $R_i=10$ kΩ gives electronic $K_d=R_fC_i=0.01$ s and $T_f=R_iC_i=0.001$ s. | Damping of a measured position response. |
| Digital PI or PID | Firmware or PLC parameters store gains, sample interval, filter time and actuator limits. The integral state is accumulated each sample; a filtered difference estimates derivative action. | Current, speed, temperature, voltage or position, according to the measurement and actuator model. |

The component examples specify voltage-domain transfer functions. With sensor sensitivity $S_q$ in V/m and actuator force gain $A_f$ in N/V, the physical controller is $C_{physical}=A_fS_qC_{electronic}$. A motor's force or torque mapping depends on current, torque constant and transmission geometry. PWM duty sets a driver's average voltage; an inner current loop can supply the calibrated force relation used by an outer position controller.

A resistor across an integrating capacitor creates a leaky integrator with finite DC gain. Reset discharges or reinitialises the integral state. Anti-windup limits or corrects accumulated integral action during actuator saturation. Derivative filtering gives finite high-frequency gain. Applying derivative to measured position uses $u=K_pe+K_i\int e\thinspace dt-K_d\dot q$; its reference numerator is $K_ps+K_i$ and its characteristic denominator retains $K_d$. This implementation changes the reference-step response and avoids differentiating the command step.
## Python calculations
The coefficients of a transfer-function polynomial are listed in descending powers of $s$. Thus `[m, b, k]` represents $ms^2+bs+k$. Defining `s` as a transfer-function variable allows the controller equation to be entered directly. The following calculation starts from the force balance, constructs the plant and controller, closes negative feedback, and evaluates poles and step measures. It uses the public `python-control` API independently of the app.

```python
import control as ct
import numpy as np

# m*qddot + b*qdot + k*q = u: kg, N s/m, N/m, and force in N.
m, b, k = 1.0, 10.0, 20.0
P = ct.tf([1.0], [m, b, k])
# tf constructs a transfer function from numerator and denominator coefficients.
# C = Kp + Ki/s + Kd*s; gains have units N/m, N/(m s), N s/m.
Kp, Ki, Kd = 30.0, 70.0, 0.0
s = ct.tf("s")
C = Kp + Kd*s
if Ki != 0.0:  # Active integral action contributes Ki/s.
    C = C + Ki/s
L = C * P
# L is the open-loop transfer function used in the feedback equation.
# T = L/(1+L): sign=-1 explicitly selects negative unity feedback.
T = ct.feedback(L, 1.0, sign=-1)
poles = ct.poles(T)
# poles returns the closed-loop modes; negative real parts give decay.
routh_margin = (b + Kd)*(k + Kp) - m*Ki
print("Characteristic poles:", poles)
print("Routh inequality margin:", routh_margin)
assert routh_margin > 0 and np.all(poles.real < 0)
# A unit position-reference step starts from rest; q0=0.
q_final = float(ct.dcgain(T))
# dcgain evaluates the constant-input gain, giving the stable unit-step final value.
error_final = 1.0 - q_final
print("Final position (m), tracking error (m):", q_final, error_final)
time = np.linspace(0.0, 12.0, 4801)
# step_info simulates the unit step and extracts rise, settling and overshoot.
# Supply the theoretical final output and the chosen 2% settling tolerance.
info = ct.step_info(T, timepts=time, final_output=q_final,
                    SettlingTimeThreshold=0.02, RiseTimeLimits=(0.1, 0.9))
for key in ("RiseTime", "SettlingTime", "Overshoot"):
    print(key, info[key])  # Read a named measure from the returned dictionary.
```

The final position is 1 m, the final tracking error is zero, and the Routh margin is 430. `step_info` uses sampled finite-window estimates; the app additionally uses its remaining-transient bound when confirming settling. The numerical readouts can therefore differ slightly.

1. Change one of $m$, $b$ or $k$. Predict and calculate the resulting pole changes.
2. Compare the PI baseline with a PID setting by increasing $K_d$. Evaluate rise,
   settling, overshoot and the required measurement bandwidth together.
3. Derive the Routh inequality from the cubic coefficients and find the maximum
   permitted integral gain for fixed $K_p$ and $K_d$.
4. Repeat the settling calculation with `SettlingTimeThreshold=0.05`. Relate the
   result to the 5% band and record the tolerance with the reported time.

The stability assertion checks a mathematical requirement as the model or gains change. The printed response measures provide the comparison for each exercise.
## MATLAB calculations
This complete exercise requires **Control System Toolbox**. The MATLAB code was reviewed against the equations; execution was unavailable in this environment. `stepinfo` receives the theoretical final value and an explicit 2% criterion. Its finite-window estimates follow MATLAB's conventions; the app's additional remaining-transient check can produce a **Not confirmed** settling readout for the same short window.

```matlab
clear; close all;
% m*qddot + b*qdot + k*q = u: kg, N s/m, N/m, and force in N.
m = 1; b = 10; k = 20;
P = tf(1, [m b k]);
% tf stores the plant as a ratio of polynomials in s.
% C = Kp + Ki/s + Kd*s, with s represented by a transfer-function variable.
Kp = 30; Ki = 70; Kd = 0;
s = tf('s');
C = Kp + Kd*s;
if Ki ~= 0 % Active integral action contributes Ki/s.
    C = C + Ki/s;
end
L = C*P;
T = feedback(L, 1, -1); % T=L/(1+L), negative unity feedback.
p = pole(T);
% pole returns the modes of the closed loop; their real parts determine decay.
routhMargin = (b+Kd)*(k+Kp) - m*Ki;
disp('Characteristic poles:'); disp(p);
fprintf('Routh inequality margin: %.6f\n', routhMargin);
assert(routhMargin > 0 && all(real(p) < 0));
qfinal = dcgain(T); % Theoretical final output for a unit reference.
efinal = 1-qfinal;
fprintf('Final position: %.6f m; tracking error: %.6f m\n', qfinal, efinal);
t = linspace(0, 12, 4801)';
y = step(T, t); % step simulates displacement for a unit reference from rest.
% stepinfo extracts response measures from y and t using qfinal as the limit.
info = stepinfo(y, t, qfinal, 'RiseTimeLimits', [0.1 0.9], ...
                'SettlingTimeThreshold', 0.02);
fprintf('Rise: %.4f s; settling: %.4f s; overshoot: %.3f %%\n', ...
        info.RiseTime, info.SettlingTime, info.Overshoot);
```
