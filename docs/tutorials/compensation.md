# Margins and compensation

## Summary and place in the course

Lectures 9 and 14–16 connect compensator pole/zero placement with frequency
response and closed-loop behaviour. This activity lets you set PI, lead,
lag, or proportional control, choose an intended crossover, and verify the
result using margins, characteristic roots, and the step response.

The important design habit is to check the whole loop after changing a
controller. A compensator changes magnitude as well as phase, so the
crossover generally moves unless the gain is adjusted. A favourable single
margin is not a substitute for checking closed-loop stability.

## Equations and parameter meanings

For unity negative feedback, the app uses

$$
L(s)=C(s)P(s),\qquad T(s)=\frac{L(s)}{1+L(s)},\qquad
S(s)=\frac{1}{1+L(s)}.
$$

If $F(s)$ denotes the controller shape before scalar gain $K$, automatic
gain implements the selected crossover $\omega_c$ by

$$
K=\frac{1}{|F(j\omega_c)P(j\omega_c)|}.
$$

This enforces unity magnitude at the selected frequency. It does not prove
there are no additional crossovers. The app lists all finite crossovers and
checks the roots of the complete characteristic polynomial.

PI uses $C(s)=K_p(1+\omega_i/s)$, with $K_i=K_p\omega_i$.
For the Lecture 15 worked design,

$$
P(s)=\frac1{s+1},\quad \omega_i=0.2,\quad\omega_c=2,
\quad K_p=\frac{\sqrt5}{\sqrt{1+(0.2/2)^2}}\approx2.22497.
$$

Thus $K_i\approx0.444994$ and
$\mathrm{PM}=180^\circ-\tan^{-1}(2)-\tan^{-1}(0.1)
\approx110.8545^\circ$. The closed-loop characteristic polynomial is
$s^2+(1+K_p)s+K_i$; its coefficients are positive, giving stability.
Integral action gives zero steady-state unit-step error for this stable loop.

The lead shape is normalised to unity DC gain:

$$
F_{\rm lead}(s)=\frac{1+s/z}{1+s/p},\quad
\alpha=\frac{1-\sin\phi_{\max}}{1+\sin\phi_{\max}},\quad
z=\omega_m\sqrt\alpha,\quad p=\frac{\omega_m}{\sqrt\alpha}.
$$

Here $0<z<p$, $\phi_{\max}$ is maximum phase lead, and $\omega_m$ is the
frequency where it occurs. At $\phi_{\max}=30^\circ$ and
$\omega_m=4$ rad s$^{-1}$, $\alpha=1/3$, $z\approx2.3094$,
$p\approx6.9282$, and $|F(j\omega_m)|=\sqrt3$.

The lag shape is $F_{\rm lag}(s)=(s+z)/(s+p)$ with $0<p<z$.
It has unity high-frequency gain and DC boost $z/p$. For $z=0.2$,
$p=0.02$, the boost is 10 and phase at 2 rad s$^{-1}$ is about
$-5.14^\circ$. Positive corner controls describe negative real pole/zero
locations. Frequencies are in rad s$^{-1}$; displayed lead angles are degrees.

## Expected usage

1. Choose **Margins and compensation**, plant **1/(s+1) · PI example**,
   and **PI**. Set the PI zero to 0.2 rad s$^{-1}$ and intended crossover
   to 2 rad s$^{-1}$. Keep automatic gain enabled.
2. Confirm $K_p\approx2.225$, $K_i\approx0.445$, and phase margin
   $110.85^\circ$. Compare the controller, plant, and loop contributions.
3. Move the PI zero towards crossover. Observe its phase penalty and the
   gain reset needed to preserve unity loop magnitude at the target.
4. Choose **Lead**, maximum lead $30^\circ$, and centre frequency 4
   rad s$^{-1}$. Check the calculated pole and zero against the equations.
5. Choose **Lag**, zero 0.2 and DC boost 10. Check that the pole is 0.02,
   then compare low-frequency improvement with the additional phase lag.
6. For the three-pole stability plant, choose proportional control and
   disable automatic gain. Compare $K=6$ with $K=10$: the first is on the
   stability boundary and the second is unstable. A final-value claim is
   inappropriate in either case.

![PI crossover design with plant 1/(s+1), zero 0.2 and intended crossover 2 rad/s](../assets/compensation.png)

The static figure shows the Lecture 15 PI design. The uncompensated
comparison retains the same scalar gain; it is not independently retuned.

![Lead maximum phase sweeps from 5 to 60 degrees with automatic crossover gain](../assets/compensation.gif)

The animation illustrates the Lecture 16 lead relationship. Maximum phase
changes from $5^\circ$ to $60^\circ$ with $\omega_m=4$ rad s$^{-1}$,
$\omega_c=2$ rad s$^{-1}$, and $P(s)=1/(s+1)$ fixed. Automatic gain is
recomputed at every frame, so both pole/zero placement and scalar gain can
change while the selected crossover remains at unity magnitude.

To recreate it, choose the same plant and **Lead**, enable automatic gain,
and set maximum-lead frequency 4 and intended crossover 2. Enter
**Record GIF** and capture $\phi_{\max}=5^\circ$, then capture
$60^\circ$ as the final state. Keep the plant, controller family, and
auto-gain mode unchanged. Select 3–8 seconds and **Create GIF**, followed
by **Download GIF**. Animation playback time is separate from the step
response's time coordinate.

## Reproduce the calculation in Python

Run from the repository root. This example uses the app's controller and
crossover helpers. It checks the PI design and the worked lead/lag sizing,
then writes a labelled figure under `.cache/tutorials`. Set `MPLBACKEND=Agg`
for a headless check.

```python
from pathlib import Path

import control as ct
import matplotlib.pyplot as plt
import numpy as np

from control_labs.model import frequency_response
from control_labs.teaching import controller, crossover_gain

plant = ct.tf([1.0], [1.0, 1.0])
zero, target = 0.2, 2.0
shape = controller("PI", zero)
kp = crossover_gain(plant, shape, target)
ki = kp * zero
loop = kp * shape * plant
closed = ct.feedback(loop)
gm, pm, phase_cross, gain_cross = ct.margin(loop)
assert np.isclose(kp, 2.22497079745)
assert np.isclose(ki, 0.44499415949)
assert np.isclose(gain_cross, 2.0)
assert np.isclose(pm, 110.85445804)
assert np.all(ct.poles(closed).real < 0.0)
assert np.isclose(1.0 - ct.dcgain(closed), 0.0, atol=1e-10)
print(f"PI: Kp={kp:.6f}, Ki={ki:.6f}, PM={pm:.4f} deg")

phi, centre = 30.0, 4.0
alpha = (1-np.sin(np.deg2rad(phi))) / (1+np.sin(np.deg2rad(phi)))
lead_zero, lead_pole = centre*np.sqrt(alpha), centre/np.sqrt(alpha)
lead = controller("Lead", lead_zero, lead_pole)
assert np.isclose(abs(ct.evalfr(lead, 1j*centre)), np.sqrt(3.0))
assert np.isclose(np.angle(ct.evalfr(lead, 1j*centre), deg=True), phi)
lag = controller("Lag", 0.2, 0.02)
assert np.isclose(ct.dcgain(lag), 10.0)
print(f"Lead: zero=-{lead_zero:.4f}, pole=-{lead_pole:.4f}")
print(f"Lag phase at 2 rad/s: {np.angle(ct.evalfr(lag, 2j), deg=True):.4f} deg")

omega = np.geomspace(0.01, 100.0, 1000)
fig, axes = plt.subplots(3, 1, figsize=(9, 9))
for label, system in [("Plant P", plant), ("Controller C", kp*shape),
                      ("Loop CP", loop)]:
    magnitude, phase = frequency_response(system, omega)
    axes[0].semilogx(omega, magnitude, label=label)
    axes[1].semilogx(omega, phase, label=label)
axes[0].axhline(0.0, color="0.5", ls=":")
axes[1].axhline(-180.0, color="0.5", ls=":")
time = np.linspace(0.0, 30.0, 1801)
for label, system in [("PI compensated", closed),
                      ("Same K, proportional only", ct.feedback(kp*plant))]:
    result = ct.step_response(system, time)
    axes[2].plot(result.time, result.outputs, label=label)
axes[0].set(xlabel="Angular frequency (rad/s)", ylabel="Magnitude (dB)",
            title=f"PI: Kp={kp:.4f}, Ki={ki:.4f}, target=2 rad/s")
axes[1].set(xlabel="Angular frequency (rad/s)", ylabel="Phase (deg)")
axes[2].set(xlabel="Time (s)", ylabel="Output", title="Unit reference step")
for ax in axes:
    ax.grid(True)
    ax.legend(fontsize=8)
fig.tight_layout()
output = Path(".cache/tutorials")
output.mkdir(parents=True, exist_ok=True)
fig.savefig(output / "compensation-python.png", dpi=150)
plt.show()
```

## Equivalent calculation in MATLAB

This code requires MATLAB Control System Toolbox. It has not been executed
in the Python development environment.

```matlab
clear; close all;
s = tf('s');
P = 1/(s+1); wi = 0.2; wc = 2;
F = 1+wi/s;
Kp = 1/abs(evalfr(P*F, 1i*wc)); Ki = Kp*wi;
L = Kp*F*P; T = feedback(L, 1);
[gm, pm, wpc, wgc] = margin(L);
assert(abs(Kp-2.22497079745) < 1e-9);
assert(abs(Ki-0.44499415949) < 1e-9);
assert(abs(wgc-2) < 1e-9);
assert(abs(pm-110.85445804) < 1e-6);
assert(all(real(pole(T)) < 0));
assert(abs(1-dcgain(T)) < 1e-10);
fprintf('Kp=%.6f, Ki=%.6f, PM=%.4f deg\n', Kp, Ki, pm);
phi = 30; wm = 4;
alpha = (1-sind(phi))/(1+sind(phi));
z = wm*sqrt(alpha); p = wm/sqrt(alpha);
Flead = (1+s/z)/(1+s/p);
assert(abs(abs(evalfr(Flead, 1i*wm))-sqrt(3)) < 1e-10);
Flag = (s+0.2)/(s+0.02);
assert(abs(dcgain(Flag)-10) < 1e-10);
fprintf('Lead zero=-%.4f, pole=-%.4f\n', z, p);
fprintf('Lag phase at 2 rad/s=%.4f deg\n', rad2deg(angle(evalfr(Flag, 2i))));
figure; margin(L); grid on;
title('PI loop: selected crossover 2 rad/s');
figure;
step(T, feedback(Kp*P, 1), linspace(0, 30, 1801));
grid on; legend('PI compensated', 'Same K, proportional only');
title('Unit reference step');
```

## Questions to take back to the lectures

- Why must the lead magnitude boost be included when resetting loop gain?
- Why is zero step error from PI conditional on closed-loop stability?
- What does the same-gain comparison reveal that an independently retuned
  comparison could obscure?
