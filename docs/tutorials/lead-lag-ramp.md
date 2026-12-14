# Lead and lag for a unit-ramp tracking requirement
[Tutorial home](../README.md) · [Unit-step comparison](margin-design.md)
## Lecture 16 design brief
Open **Bode margin design** and choose **Lecture 16 · Unit-ramp tracking**. Use unity negative feedback, $P(s)=1/[s(1+s/2)(1+s/8)]$, and crossover $\omega_c=2$ rad s$^{-1}$. Aim for phase margin at least $55^\circ$, gain margin at least 12 dB and unit-ramp error at most 0.4. The integrator in the plant gives zero unit-step error for all three stable designs. Use the ramp error to distinguish their low-frequency tracking.
## Place lead and keep the crossover
Start with **Lead at 2 rad/s** and maximum lead $0^\circ$. The gain is $K_0=1/|P(2j)|=\sqrt{34}/2$. Read the phase margin at 2 rad s$^{-1}$ and the gain margin at the phase crossover of 4 rad s$^{-1}$. For $30^\circ$ maximum lead centred on crossover, the zero and pole are $-2/\sqrt{3}$ and $-2\sqrt{3}$. The lead has magnitude $\sqrt{3}$ at crossover and unity gain at DC. Reset the loop gain to $K_0/\sqrt{3}$. Predict what that reduction does to ramp tracking before moving the slider.

![Gain-only to lead at fixed crossover, showing both margins and ramp error](../assets/lect16-lead.gif)
[End-state still](../assets/lect16-lead.png)
## Recover ramp tracking with lag
Select **Lead and lag at 2 rad/s**. The lead stays at $30^\circ$. Raise the lag DC gain boost from 1 to 2. At the endpoint $C_{\mathrm{lag}}=(s+0.08)/(s+0.04)$. Both lag corners lie below crossover, so lag changes the low-frequency gain much more than the gain at crossover. Set $K=1/|C_{\mathrm{lead}}(2j)C_{\mathrm{lag}}(2j)P(2j)|$. The velocity constant is $K_v=\lim_{s\to0}sL(s)=KC_{\mathrm{lag}}(0)$. Once the closed-loop poles have been verified, the unit-ramp error is $1/K_v$.

![Lead to lead plus lag at fixed crossover, showing both margins and ramp error](../assets/lect16-lead-lag.gif)
[End-state still](../assets/lect16-lead-lag.png)

| Design | Reset gain | Phase margin | Gain margin | Unit-ramp error |
| --- | ---: | ---: | ---: | ---: |
| Gain only | 2.9155 | 30.96° | 10.71 dB | 0.343 |
| Lead | 1.6833 | 60.96° | 14.73 dB | 0.594 |
| Lead and lag | 1.6822 | 59.82° | 14.62 dB | 0.297 |

Compare the unit-step responses as a separate check. The final design has a slow pole near $-0.082$ s$^{-1}$ with a small step-response coefficient. The full lead–lag response enters the 2% band at about 2.67 s, compared with 2.95 s for lead alone. Read the full response as well as the pole locations.

![Unit-step responses of all three designs with the 2% band](../assets/lect16-step-comparison.png)

In the Lecture 14 [gain sweep](../assets/lect14-gain-margins.gif), the phase stays fixed as $K$ changes. Its [printed still](../assets/lect14-gain-margins.png) shows the $-13.98$ dB unity-loop level on the unscaled cubic plant at $K=5$.
## Python calculation
```python
import control as ct
import numpy as np

s = ct.tf([1, 0], [1])
plant = 1/(s*(1+s/2)*(1+s/8))
lead = (1+s/(2/np.sqrt(3)))/(1+s/(2*np.sqrt(3)))
lag = (s+.08)/(s+.04)
for shape, dc_boost in ((1, 1), (lead, 1), (lead*lag, 2)):
    gain = 1/abs(ct.evalfr(plant*shape, 2j))
    loop = gain*shape*plant
    assert np.all(ct.poles(ct.feedback(loop)).real < 0)
    gm, pm, phase_cross, gain_cross = ct.margin(loop)
    assert np.isclose(gain_cross, 2)
    # The integrator residue in P and the lead's DC gain are both one.
    error = 1/(gain*dc_boost)
    print(f"K={gain:.4f}, PM={pm:.2f}, GM={20*np.log10(gm):.2f}, ramp error={error:.3f}")
assert pm >= 55 and 20*np.log10(gm) >= 12 and error <= .4
```
## MATLAB calculation
```matlab
s = tf('s');
P = 1/(s*(1+s/2)*(1+s/8));
lead = (1+s/(2/sqrt(3)))/(1+s/(2*sqrt(3)));
lag = (s+0.08)/(s+0.04);
shapes = {1, lead, lead*lag};
boost = [1, 1, 2];
for n = 1:numel(shapes)
    K = 1/abs(evalfr(P*shapes{n}, 2i));
    L = K*P*shapes{n};
    assert(all(real(pole(feedback(L,1))) < 0));
    [gm, pm, ~, wc] = margin(L);
    eRamp = 1/(K*boost(n));
    fprintf('wc=%.3f, PM=%.2f, GM=%.2f, ramp error=%.3f\n', wc, pm, 20*log10(gm), eRamp);
end
assert(pm >= 55 && 20*log10(gm) >= 12 && eRamp <= 0.4);
```
