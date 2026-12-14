# Bode margin design
[Tutorial home and interactive workflow](../README.md)

For the Lecture 16 exercise with a plant integrator and a ramp-tracking target, choose **Lecture 16 · Unit-ramp tracking** in the app and follow the [lead–lag ramp tutorial](lead-lag-ramp.md).
## Summary and place in the course
In Lectures 9 and 14–16, gain and phase margins describe how far the open loop is from the critical point at unity magnitude and $-180^\circ$. Open **Bode margin design** in the course application, or run `margin_design_app.py` as a standalone activity. The three experiments use the same plant so you can compare a lead that preserves steady-state error, a lead that fixes crossover, and a lag that improves steady-state tracking at fixed crossover.
## Read the margins
Use unity negative feedback with $L(s)=C(s)P(s)$ and $P(s)=1/(s+1)^3$. The grey curves are the fixed uncompensated loop $L_0=K_0P$, with $K_0=3^{3/2}$. This gain gives a crossover of $\sqrt{2}$ rad s$^{-1}$ because $|P(j\omega)|=(1+\omega^2)^{-3/2}$. The coloured curves show the loop with the current compensator.

Find the **gain crossover** $\omega_{gc}$ where the magnitude crosses 0 dB. At that frequency, read the vertical distance from $-180^\circ$ to the phase curve. This signed distance is the phase margin. Find the **phase crossover** $\omega_{pc}$ where the phase crosses $-180^\circ$. Read the signed distance from the magnitude curve up to 0 dB at that frequency. This is the gain margin in dB.
<!-- -->
$$
\mathrm{PM}=180^\circ+\angle L(j\omega_{gc}),\qquad
\mathrm{GM}_{\rm dB}=-20\log_{10}|L(j\omega_{pc})|.
$$
<!-- -->
The reference loop gives $15.79^\circ$ and $3.75$ dB. Each animation starts at this loop, and its axes stay fixed as the compensator changes. Follow the margin markers between the panels as their frequencies move. Each plotted loop in these sweeps has one positive gain crossover and one positive phase crossover. For other plants, check every crossing and use the characteristic roots to determine closed-loop stability. A loop with no finite $-180^\circ$ crossing has no gain margin segment to draw.

For this stable type-0 loop, the final unit-step tracking error is $e_\infty=1/[1+L(0)]$. This follows from the DC gain of the sensitivity $S=1/(1+L)$. Check the closed-loop poles before using the final-value calculation.
## 1. Lead with fixed DC gain
Choose **Lead with fixed DC gain** under **Experiment**. Start with **Maximum lead (°)** at 0 and keep the **Frequency of maximum lead** at $\sqrt{2}$ rad s$^{-1}$. Predict what happens to the 0 dB crossing before increasing the lead to $40^\circ$.

The controller is $C=K F_{\rm lead}$, with $F_{\rm lead}=(1+s/z)/(1+s/p)$ and $z<p$ for positive lead. For a requested peak phase $\phi_m$ centred at $\omega_m$, the corner frequencies are
<!-- -->
$$
\alpha=\frac{1-\sin\phi_m}{1+\sin\phi_m},\qquad
z=\omega_m\sqrt{\alpha},\qquad p=\frac{\omega_m}{\sqrt{\alpha}}.
$$
<!-- -->
$F_{\rm lead}(0)=1$, so fixing $K=K_0$ preserves $e_\infty$. Above the zero, the magnitude lift moves the gain crossover towards higher frequency. There the plant has more phase lag and the compensator contributes less than its peak lead. In this sweep the phase margin rises at first and then falls as the lead increases. Compare the margin at about $30^\circ$ with the $40^\circ$ endpoint.

![Fixed DC gain lead sweep with phase and gain margins on the compensated Bode plots](../assets/margin-design-lead-dc.gif)
[Still image](../assets/margin-design-lead-dc.png)
## 2. Lead at fixed crossover
Choose **Lead at fixed crossover** and repeat the same sweep. Keep $\omega_m=\sqrt{2}$ rad s$^{-1}$ so the lead is greatest at the target crossover. At each setting, choose the scalar gain required to reach 0 dB at the target frequency $\omega_t$.
<!-- -->
$$
K=\frac{1}{|F_{\rm lead}(j\omega_t)P(j\omega_t)|}.
$$
<!-- -->
This gain falls as the compensator's magnitude at crossover rises. Both lead variants shift the phase crossover in the same way for a given pole and zero, since a positive scalar gain leaves phase unchanged. The reduced gain increases the gain margin and also increases the step error.

![Fixed crossover lead sweep with phase and gain margins on the compensated Bode plots](../assets/margin-design-lead-crossover.gif)
[Still image](../assets/margin-design-lead-crossover.png)

Try a design specification of **phase margin at least 50°**, **gain margin at least 6 dB**, and **gain crossover at $\sqrt{2}$ rad s$^{-1}$**. With the lead centred at crossover, the required phase contribution is $50^\circ-15.79^\circ\approx34.21^\circ$. Try the next whole-degree setting, $35^\circ$. This gives $z\approx0.736$ rad s$^{-1}$, $p\approx2.717$ rad s$^{-1}$ and $K\approx2.705$. Check that the margins are $50.79^\circ$ and $10.54$ dB and that the closed loop is stable. The final error increases to approximately 0.270 for a unit step. Include that change when deciding if the design suits the application.
## 3. Lag at fixed crossover
Choose **Lag at fixed crossover** and leave **Lag zero z** at 0.15 rad s$^{-1}$. Increase **DC gain boost z/p** from 1 to 4. The shape $F_{\rm lag}=(s+z)/(s+p)$ gives DC gain $z/p$ and unity high-frequency gain. The gain is again recomputed from $|KF_{\rm lag}(j\omega_t)P(j\omega_t)|=1$.

At crossover, both corners are already below the frequency of interest. The added phase lag there is small, but enough to reduce the phase margin of this loop. The phase crossover moves left to a frequency where the loop has greater magnitude, which reduces the gain margin. Compare the final error with the previous two runs. At a fixed boost, moving both lag corners lower reduces the phase penalty near crossover and puts the lag pole at a lower frequency. Check the response over a long enough interval to see the slower mode.

![Fixed crossover lag sweep with phase and gain margins on the compensated Bode plots](../assets/margin-design-lag.gif)
[Still image](../assets/margin-design-lag.png)
## Compare the endpoints
Read the final frame of each GIF and compare it with the baseline. The table gives rounded values. All four closed loops are stable.

| Loop | Gain crossover (rad s$^{-1}$) | Phase crossover (rad s$^{-1}$) | Phase margin | Gain margin | Unit-step final error |
|---|---:|---:|---:|---:|---:|
| Uncompensated | 1.414 | 1.732 | $15.79^\circ$ | 3.75 dB | 0.1614 |
| $40^\circ$ lead with fixed DC gain | 2.243 | 2.923 | $19.22^\circ$ | 4.78 dB | 0.1614 |
| $40^\circ$ lead at fixed crossover | 1.414 | 2.923 | $55.79^\circ$ | 11.41 dB | 0.2921 |
| Lag with DC boost 4 at fixed crossover | 1.414 | 1.645 | $11.26^\circ$ | 2.76 dB | 0.0461 |

Try moving the centre of the lead below $\sqrt{2}$ rad s$^{-1}$ in the fixed-crossover experiment. Predict the change in phase margin before measuring it. If the design also needs $e_\infty\leq0.17$, consider adding a lag section in series with the fixed-crossover lead. Recompute the overall gain from the product of both shapes at crossover, then check the resulting margins, poles and final error again.
## Python calculations
Use the same plant and controller settings as in the activity. The code evaluates the frequency response at the intended crossover to set $K$, then calculates the actual crossovers and checks stability.
```python
import control as ct
import numpy as np

s = ct.tf([1, 0], [1])  # Transfer-function variable s.
plant = 1/(s+1)**3
target = np.sqrt(2)
baseline_gain = 1/abs(ct.evalfr(plant, 1j*target))

def lead(angle):
    sine = np.sin(np.deg2rad(angle))
    alpha = (1-sine)/(1+sine)
    zero, pole = target*np.sqrt(alpha), target/np.sqrt(alpha)
    return (1+s/zero)/(1+s/pole)

def gain_at_crossover(shape):
    return 1/abs(ct.evalfr(shape*plant, 1j*target))

def report(label, shape, gain):
    loop = gain*shape*plant
    closed = ct.feedback(loop, 1)  # Unity negative feedback.
    assert np.all(ct.poles(closed).real < 0)
    # margin returns gain margin as a ratio, followed by phase margin in degrees.
    # The phase crossover frequency precedes the gain crossover frequency.
    gm, pm, w_pc, w_gc = ct.margin(loop)
    gm_db = 20*np.log10(gm)
    error = 1/(1+float(ct.dcgain(loop)))
    print(f"{label}: ωgc={w_gc:.3f}, ωpc={w_pc:.3f} rad/s, "
          f"PM={pm:.2f}°, GM={gm_db:.2f} dB, e∞={error:.4f}")
    return w_gc, pm, gm_db

lead_40 = lead(40)
lag = (s+0.15)/(s+0.15/4)
report("Uncompensated", 1, baseline_gain)
report("Lead with fixed DC gain", lead_40, baseline_gain)
report("Lead at fixed crossover", lead_40, gain_at_crossover(lead_40))
report("Lag at fixed crossover", lag, gain_at_crossover(lag))
worked_lead = lead(35)
w_gc, pm, gm_db = report("Worked lead design", worked_lead, gain_at_crossover(worked_lead))
assert np.isclose(w_gc, target) and pm >= 50 and gm_db >= 6
```
## MATLAB calculations
This equivalent calculation requires Control System Toolbox. It checks each closed loop before using its DC gain for the final error. MATLAB execution remains unverified.
```matlab
s = tf('s');
P = 1/(s+1)^3;
target = sqrt(2);
gainAtCrossover = @(F) 1/abs(evalfr(F*P, 1i*target));
K0 = gainAtCrossover(1);

alpha = (1-sind(40))/(1+sind(40));
z = target*sqrt(alpha);
p = target/sqrt(alpha);
lead40 = (1+s/z)/(1+s/p);
lag = (s+0.15)/(s+0.15/4);
report('Uncompensated', K0*P);
report('Lead with fixed DC gain', K0*lead40*P);
report('Lead at fixed crossover', gainAtCrossover(lead40)*lead40*P);
report('Lag at fixed crossover', gainAtCrossover(lag)*lag*P);

alpha = (1-sind(35))/(1+sind(35));
workedLead = (1+s/(target*sqrt(alpha)))/(1+s/(target/sqrt(alpha)));
[w_gc, pm, gm_db] = report('Worked lead design', ...
    gainAtCrossover(workedLead)*workedLead*P);
assert(abs(w_gc-target) < 1e-6 && pm >= 50 && gm_db >= 6);

function [w_gc, pm, gm_db] = report(label, L)
    T = feedback(L, 1);
    assert(all(real(pole(T)) < 0));
    % margin reports phase crossover before gain crossover, both in rad/s.
    [gm, pm, w_pc, w_gc] = margin(L);
    gm_db = 20*log10(gm);
    error = 1-dcgain(T);
    fprintf('%s: w_gc=%.3f, w_pc=%.3f rad/s, PM=%.2f deg, GM=%.2f dB, error=%.4f\n', ...
        label, w_gc, w_pc, pm, gm_db, error);
end
```
