# Lead, lag and PID on the same plant
[All tutorials](../README.md) · [Physical models and PID](pid.md) · [Margins and compensation](compensation.md)
## Purpose and place in the course
Lectures 9 and 14–16 use controller poles and zeros to shape low-frequency accuracy and the response near crossover. This activity connects those designs to the mass–spring–damper example in Lecture 1. Every controller acts on the same physical plant, receives the same 1 m position-reference step and starts from rest. Each lead or lag study includes a proportional baseline and an editable PI or filtered PID controller for comparison.

The comparison separates the effects of controller shape, gain normalisation and integral action. Lead can provide the same mathematical action as a filtered proportional–derivative controller. Lag introduces a decaying integral state with finite DC gain. Their relationship to PID follows from their transfer functions and the resulting complete loop.
## Plant, feedback and parameter meanings
The displacement $q$ in m, force $u$ in N and position reference $r$ in m satisfy
<!-- -->
$$
m\ddot q+b\dot q+kq=u,\qquad P(s)=\frac{1}{ms^2+bs+k},\qquad e=r-q.
$$
<!-- -->
The adjustable plant parameters are mass $m$ in kg, damping $b$ in N s/m and stiffness $k$ in N/m. The worked plant has $m=1$, $b=10$ and $k=20$. For controller $C(s)$ and negative unity feedback,
<!-- -->
$$
L(s)=C(s)P(s),\qquad T(s)=\frac{Q(s)}{R(s)}=\frac{L(s)}{1+L(s)}.
$$
<!-- -->
The controller converts displacement error to force, so its gain has units N/m. A controller Bode plot describes that relationship; a magnitude in dB uses a reference gain of 1 N/m. Its phase and corners help explain the controller's contribution to the loop. Assess closed-loop stability from the complete characteristic roots.
## Lead as a filtered derivative controller
The selected lead controller is
<!-- -->
$$
C_{\mathrm{lead}}(s)=K\frac{1+s/z}{1+s/p},\qquad 0<z<p.
$$
<!-- -->
The positive corner frequencies $z$ and $p$ locate the zero at $-z$ and pole at $-p$, in rad/s. This form has DC gain $K$ and high-frequency gain $Kp/z$. Its exact decomposition is
<!-- -->
$$
C_{\mathrm{lead}}(s)=K+K\left(\frac{1}{z}-\frac{1}{p}\right)\frac{s}{1+s/p}.
$$
<!-- -->
Thus the equivalent filtered PD parameters are $K_p=K$, $K_d=K(1/z-1/p)$ and filter time $T_f=1/p$. The derivative gain is positive because $z<p$. The filter bounds the controller's high-frequency gain.

The activity specifies maximum phase lead $\phi_{\max}$ in degrees and its centre frequency $\omega_m$ in rad/s. They determine the corners through
<!-- -->
$$
\alpha=\frac{1-\sin\phi_{\max}}{1+\sin\phi_{\max}},\qquad z=\omega_m\sqrt\alpha,\qquad p=\frac{\omega_m}{\sqrt\alpha}.
$$
<!-- -->
For $K=300$, $\phi_{\max}=30^\circ$ and $\omega_m=10$ rad/s, the corners are approximately 5.7735 and 17.3205 rad/s. The equivalent filtered derivative has $K_d\approx34.641$ N s/m and $T_f\approx0.057735$ s. The P baseline retains $K_p=300$, giving the same DC controller gain.
## Lag as a leaky integral controller
The selected lag controller uses
<!-- -->
$$
C_{\mathrm{lag}}(s)=K\frac{s+z}{s+p},\qquad 0<p<z.
$$
<!-- -->
Its high-frequency gain is $K$, and its DC gain is $Kz/p$. The ratio $z/p$ is the DC boost. Its decomposition is
<!-- -->
$$
C_{\mathrm{lag}}(s)=K+\frac{K(z-p)}{s+p}.
$$
<!-- -->
The additional controller state therefore has integral gain $K(z-p)$ and decays at rate $p$. A finite $p$ gives finite low-frequency gain. As $p$ approaches zero with $z$ fixed, this form approaches a PI controller with $K_p=K$ and $K_i=Kz$.

For $K=300$, $z=0.2$ rad/s and DC boost 10, the pole is at $-0.02$ rad/s and the leaky integral gain is 54 N/(m s). The lag and P baseline share high-frequency gain 300; their DC gains are 3000 and 300 respectively. This gain policy keeps the selected scalar gain fixed while exposing the effect of the lag shape.
## PI and filtered PID comparison
The reference controller has independently adjustable parameters in
<!-- -->
$$
C_{\mathrm{PID}}(s)=K_p+\frac{K_i}{s}+\frac{K_ds}{1+T_fs}.
$$
<!-- -->
The PI preset is $K_p=30$, $K_i=70$ and $K_d=0$. The PID preset is $K_p=350$, $K_i=300$, $K_d=50$ with $T_f=0.02$ s. Their gains have units N/m, N/(m s) and N s/m. The derivative filter time is in seconds. Its additional pole belongs in the complete stability calculation.

The plant and input are common to all curves. Each reference controller uses the displayed gains; the comparison holds these design choices as given. Lead and the P baseline share DC gain. Lag and the P baseline share high-frequency gain. The PI and PID gains can be edited to investigate a separate design, including a chosen crossover or transient requirement.

For stable type-0 feedback around this plant, a finite controller DC gain gives
<!-- -->
$$
q_\infty=\frac{C(0)}{k+C(0)},\qquad e_\infty=1-q_\infty=\frac{k}{k+C(0)}.
$$
<!-- -->
The lead example therefore has $q_\infty=0.9375$ m and $e_\infty=0.0625$ m. The lag example gives $q_\infty=150/151\approx0.993377$ m and $e_\infty=1/151\approx0.006623$ m. Stable PI or PID with active ideal integral action gives zero constant-reference error in this model. Compare this accuracy with settling, overshoot, controller bandwidth and the force available from the actuator.
## Interpreting the activity
The following settings define the worked comparisons. All use initial rest and a 1 m position-reference step.

| Quantity | Lead example | Lag example |
|---|---|---|
| Plant $m,b,k$ | $1$ kg, $10$ N s/m, $20$ N/m | Same plant |
| Scalar gain $K$ | $300$ N/m, DC gain | $300$ N/m, high-frequency gain |
| Controller shape | $\phi_{\max}=30^\circ$, $\omega_m=10$ rad/s | $z=0.2$ rad/s, $z/p=10$ |
| P baseline | $K_p=300$ N/m | $K_p=300$ N/m |
| Editable comparison | PID: $K_p=350$, $K_i=300$, $K_d=50$, $T_f=0.02$ s | Same filtered PID |

Keep the physical plant and the input fixed while changing one controller parameter. Increasing phase lead separates the lead pole and zero and changes high-frequency gain. Moving its centre changes where the controller contributes phase. Increasing lag DC boost raises low-frequency gain and moves its pole closer to the origin; the resulting slow state can extend the response tail.

The figures show displacement against physical time and controller magnitude and phase against angular frequency. The performance measures include complete characteristic roots, stability, rise, settling, observed overshoot and final error. Rise and settling use the theoretical final displacement. A short window can leave a timing condition unobserved or unconfirmed.

The worked algebra above uses $\phi_{\max}=30^\circ$. The static figure below shows the final setting of the animated sweep, $\phi_{\max}=50^\circ$, together with the P baseline and filtered PID comparison.

![Lead at 50 degrees compared with P and filtered PID on the same mass–spring–damper plant](../assets/lead-lag.png)

The animation increases maximum phase lead from $5^\circ$ to $50^\circ$. It keeps $K=300$, $\omega_m=10$ rad/s, $m=1$, $b=10$ and $k=20$ fixed. The filtered PID comparison uses $K_p=350$, $K_i=300$, $K_d=50$ and $T_f=0.02$ s. Every frame shows a 1 s physical response; the complete GIF plays for 8 s. The current parameter values remain visible while each response is recalculated.

![Lead phase increases from 5 to 50 degrees with fixed plant, reference and filtered PID comparison](../assets/lead-lag.gif)
## Lead and lag comparisons
Both animations retain the same mass–spring–damper plant and 1 m position-reference step. The selected compensator appears alongside the P baseline and filtered PID with $K_p=350$, $K_i=300$, $K_d=50$ and $T_f=0.02$ s. These two comparison controllers remain fixed while the selected compensator changes. Each animation plays for 8 s. The physical response window is specified independently for each study.

| Study | Controller settings | Comparisons | Physical window |
|---|---|---|---|
| Lead | $K=300$, $\phi_{\max}:5^\circ\to50^\circ$, $\omega_m=10$ rad/s | P with $K_p=300$; fixed PID above | 0–1 s |
| Lag | $K=30$, $z=0.2$ rad/s, $z/p:2\to20$ | P with $K_p=30$; fixed PID above | 0–30 s |

Increasing $\phi_{\max}$ at fixed centre frequency separates the lead pole and zero and raises high-frequency gain. Its DC gain remains $K=300$, so the stable final displacement remains 0.9375 m while the transient changes. The P baseline has the same final displacement; PID reaches the 1 m reference through integral action. Relate the moving corners to the equivalent filtered derivative gain and filter time, then compare overshoot and settling across the three responses.

![Lead phase increases from 5 to 50 degrees alongside the P baseline and fixed PID response](../assets/lead-comparison.gif)

The lag animation uses $K=30$ N/m. The worked algebra earlier uses $K=300$ N/m. In this additional study, $z=0.2$ rad/s and DC boost increases from 2 to 20, moving $p$ from 0.1 to 0.01 rad/s. High-frequency controller gain stays at 30 N/m, and DC gain increases from 60 to 600 N/m.

The lag response's stable final displacement increases from 0.75 m to approximately 0.967742 m, reducing final error from 0.25 m to approximately 0.032258 m. The response approaches its final value with no observed overshoot. Its 2% settling time increases from approximately 14.10 s to 23.09 s. The P baseline finishes at 0.6 m and PID finishes at 1 m. The 30 s physical view includes the slow lag settling intervals; the PID transient occupies the beginning of this interval. Compare final accuracy and response duration together.

![Lag DC boost increases from 2 to 20 alongside the P baseline and fixed PID response](../assets/lag-comparison.gif)
## Implementation meaning
A lead network can be implemented as a proportional path combined with a filtered differentiating path, using the parameters in its exact decomposition. A lag network can use a proportional path and an integrator with deliberate leakage. Resistance and capacitance values or digital gain and filter parameters set these actions after sensor and actuator calibration.

For an electronic voltage controller, sensor sensitivity converts displacement to measured volts and actuator gain converts command volts to force. These calibrations map electronic gains to the N/m controller gains used here. Saturation, measurement noise and derivative filtering affect the physical response. A design intended to hold a spring at a commanded displacement also needs sufficient equilibrium force.
## Calculate and modify the model in Python
The following example uses public `python-control` functions. Polynomial coefficients descend in powers of $s$, so `[m, b, k]` represents the force-balance denominator. It constructs lead, lag and filtered PID controllers, closes negative feedback and calculates their theoretical final outputs. The response samples and timing estimates connect those controller choices with the figures above.
```python
import control as ct
import numpy as np

m, b, k = 1.0, 10.0, 20.0  # kg, N s/m, N/m
P = ct.tf([1.0], [m, b, k])  # tf coefficients descend in powers of s
K, phi, centre = 300.0, 30.0, 10.0  # N/m, degrees, rad/s
alpha = (1-np.sin(np.deg2rad(phi)))/(1+np.sin(np.deg2rad(phi)))
z, p = centre*np.sqrt(alpha), centre/np.sqrt(alpha)
Clead = K*ct.tf([1/z, 1], [1/p, 1])  # DC gain K
Clag = K*ct.tf([1, 0.2], [1, 0.02])  # high-frequency gain K
Kp, Ki, Kd, Tf = 350.0, 300.0, 50.0, 0.02
Cpid = ct.tf([Kp], [1])
if Ki > 0:
    Cpid += ct.tf([Ki], [1, 0])  # add the active integral state
if Kd > 0:
    Cpid += ct.tf([Kd, 0], [Tf, 1])  # derivative with filter time Tf
# feedback forms T=C*P/(1+C*P), with negative unity feedback.
Tlead = ct.feedback(Clead*P, 1, sign=-1)
Tlag = ct.feedback(Clag*P, 1, sign=-1)
Tpid = ct.feedback(Cpid*P, 1, sign=-1)
Tbase = ct.feedback(K*P, 1, sign=-1)
print("Lead corners (rad/s):", z, p)
# Poles describe closed-loop modes; inspect their real parts for stability.
print("Lead poles:", ct.poles(Tlead))
print("Lag poles:", ct.poles(Tlag))
print("Filtered PID poles:", ct.poles(Tpid))
# Check every comparison before interpreting a constant-input final value.
all_poles = np.concatenate([ct.poles(Tbase), ct.poles(Tlead), ct.poles(Tlag), ct.poles(Tpid)])
assert np.all(all_poles.real < 0), "A comparison has a non-decaying mode."
# dcgain gives the final output of an internally stable unit-step model.
final = np.array([ct.dcgain(Tbase), ct.dcgain(Tlead), ct.dcgain(Tlag), ct.dcgain(Tpid)])
print("Final positions P, lead, lag, PID (m):", final)
print("Final tracking errors (m):", 1-final)
time = np.linspace(0.0, 12.0, 4801)
# step_response calculates output samples from rest on the physical time grid.
response = ct.step_response(Tlead, timepts=time)
print("Lead output at 12 s (m):", response.outputs[-1])
# timepts supplies the sample times; final_output supplies the theoretical final.
info = ct.step_info(Tlead, timepts=time, final_output=final[1], SettlingTimeThreshold=0.02)
# step_info estimates rise, settling and peak overshoot within that time window.
print("Rise (s), settling (s), overshoot (%):", info["RiseTime"], info["SettlingTime"], info["Overshoot"])
```
Change $m$, $b$ or $k$ and recompute the roots before interpreting a final value. Adjust the lead centre and maximum phase separately, then relate the movement of its corners to the equivalent $K_d$ and $T_f$. For lag, vary DC boost at fixed zero and inspect the long tail. Set the reference controller to the PI preset, then compare its final error and response with the lag design. Vary the PID filter time and inspect the complete characteristic roots and controller bandwidth.

`step_info` reports sampled finite-window measures. The app adds a conservative remaining-transient check when confirming settling. Use a stated tolerance such as 2% or 5% and retain the physical time window with each reported timing result.
## MATLAB equivalent
This complete calculation requires Control System Toolbox. It has not been run in the Python cloud environment. The negative feedback, final-output calculation and controller normalisations match the Python example.
```matlab
clear;
m = 1; b = 10; k = 20; % kg, N s/m, N/m
P = tf(1, [m b k]); % tf coefficients descend in powers of s
K = 300; phi = 30; centre = 10;
alpha = (1-sind(phi))/(1+sind(phi));
z = centre*sqrt(alpha); p = centre/sqrt(alpha);
Clead = K*tf([1/z 1], [1/p 1]); % DC gain K
Clag = K*tf([1 0.2], [1 0.02]); % high-frequency gain K
Kp = 350; Ki = 300; Kd = 50; Tf = 0.02;
Cpid = tf(Kp, 1);
if Ki > 0
    Cpid = Cpid + tf(Ki, [1 0]); % add the active integral state
end
if Kd > 0
    Cpid = Cpid + tf([Kd 0], [Tf 1]); % filtered derivative
end
% feedback forms T=C*P/(1+C*P), with negative unity feedback.
Tlead = feedback(Clead*P, 1, -1);
Tlag = feedback(Clag*P, 1, -1);
Tpid = feedback(Cpid*P, 1, -1);
Tbase = feedback(K*P, 1, -1);
disp('Lead corners (rad/s):'); disp([z p]);
% pole returns the closed-loop modes used to assess stability.
disp('Lead poles:'); disp(pole(Tlead));
disp('Lag poles:'); disp(pole(Tlag));
disp('Filtered PID poles:'); disp(pole(Tpid));
% Check every comparison before interpreting a constant-input final value.
allPoles = [pole(Tbase); pole(Tlead); pole(Tlag); pole(Tpid)];
assert(all(real(allPoles) < 0), 'A comparison has a non-decaying mode.');
% dcgain gives the final output of an internally stable unit-step model.
final = [dcgain(Tbase) dcgain(Tlead) dcgain(Tlag) dcgain(Tpid)];
disp('Final positions P, lead, lag, PID (m):'); disp(final);
disp('Final tracking errors (m):'); disp(1-final);
t = linspace(0, 12, 4801)';
y = step(Tlead, t); % step computes output samples from rest.
disp('Lead output at 12 s (m):'); disp(y(end));
% Supply the sample times, theoretical final output and 2% settling band.
% stepinfo extracts rise time, settling time and peak overshoot from the samples.
info = stepinfo(y, t, final(2), 'SettlingTimeThreshold', 0.02);
disp('Rise (s), settling (s), overshoot (%):');
disp([info.RiseTime info.SettlingTime info.Overshoot]);
```
