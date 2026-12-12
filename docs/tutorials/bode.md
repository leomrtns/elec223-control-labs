# Bode construction and the meaning of frequency response
[Tutorial home and interactive workflow](../README.md)
## Summary and place in the course
Lecture 14 builds Bode plots by adding the contributions of individual factors. This activity shows those contributions, their sum, straight-line approximations, and a sinusoidal input/output probe at one selected frequency.

The connection between the frequency-domain graph and the time-domain sinusoid is central: a point on the Bode plot describes an amplitude ratio and a phase difference for a sinusoidal particular solution. The complete time response also includes the contribution of initial conditions and input transients. These relationships underpin the compensation designs in Lectures 15–16.
## Equations and parameter meanings
The basic first-order model is
<!-- -->
$$
G(s)=\frac{K}{1+s/a}=\frac{Ka}{s+a},\qquad K>0,\ a>0.
$$
<!-- -->
The pole is $s=-a$, and $a$ is a positive angular corner frequency in rad s$^{-1}$. The factor is normalised to unity at DC, so changing $a$ keeps $G(0)=K$ fixed. At $a=1$, $K=10$, it matches the lecture's $10/(s+1)$ example. For other $a$, it differs from $K/(s+a)$, whose DC gain is $K/a$.

At the corner frequency,
<!-- -->
$$
|G(ja)|=\frac{K}{\sqrt2},\quad
20\log_{10}|G(ja)|=20\log_{10}K-3.0103\text{ dB},\quad
\angle G(ja)=-45^\circ.
$$
<!-- -->
The factorised model, including an optional zero and integrator, is
<!-- -->
$$
G(s)=\frac{K(1\pm s/b)}{(1+s/a)s^q},\qquad q\in\lbrace0,1\rbrace.
$$
<!-- -->
The basic model omits the zero factor. A plus sign gives a zero at $-b$; a minus sign gives a zero at $+b$. The factors have equal magnitudes and phase contributions of opposite sign because both are normalised to +1 at DC. The integrator corresponds to $q=1$.

| Factor | Magnitude contribution | Phase contribution |
|---|---|---|
| Positive gain $K$ | $20\log_{10}K$ | $0^\circ$ |
| Pole $1/(1+s/a)$ | $-10\log_{10}[1+(\omega/a)^2]$ | $-\tan^{-1}(\omega/a)$ |
| LHP zero $1+s/b$ | $10\log_{10}[1+(\omega/b)^2]$ | $+\tan^{-1}(\omega/b)$ |
| RHP zero $1-s/b$ | Same as the LHP zero | $-\tan^{-1}(\omega/b)$ |
| Integrator $1/s$ | $-20\log_{10}\omega$ | $-90^\circ$ |

For $u(t)=\sin(\omega t)$, the sinusoidal particular output is
<!-- -->
$$
y_p(t)=|G(j\omega)|\sin\bigl(\omega t+\angle G(j\omega)\bigr).
$$
<!-- -->
A stable system's transients decay towards that solution. With an integrator, the zero-initial-condition output can retain a constant offset. The displayed probe evaluates $y_p$; evaluating the full response additionally requires this offset and any transient terms.
## Engineering method and interpretation
Use a factorised model to predict where a design changes gain or phase, then evaluate the exact response near the frequencies that matter. A straight-line asymptote describes the limiting slopes. Exact evaluation quantifies the departure from those limits near each corner.

| Quantity | Static example | Animated sweep |
|---|---|---|
| Model | $K/(1+s/a)$ | Same normalised factor |
| Gain $K$ | 10 | Fixed at 10 |
| Pole corner $a$ | 1 rad s$^{-1}$ | 0.2 to 5 rad s$^{-1}$ |
| Probe frequency $\omega$ | 1 rad s$^{-1}$ | Fixed at 1 rad s$^{-1}$ |
| Extra zero / integrator | Absent | Absent |
| Animation playback | — | 8 s, looping |

The static calculation at the corner gives 16.9897 dB, amplitude ratio $5\sqrt2\approx7.0711$, and phase $-45^\circ$. The 3.0103 dB separation from the intersecting magnitude asymptotes is the expected corner error. The sinusoidal probe translates these two Bode coordinates into the relative amplitude and timing of a measured output.

![Bode construction and sinusoidal probe for K=10 and pole corner 1 rad/s](../assets/bode.png)

The static figure uses the Lecture 14 first-order worked setting. Compare the exact curve with its asymptote near 1 rad s$^{-1}$, and connect the phase lag with the displacement of the output sinusoid.

![Pole corner moves from 0.2 to 5 rad/s while gain and probe frequency stay fixed](../assets/bode.gif)

The eight-second loop moves the pole left while preserving DC gain. At the fixed 1 rad s$^{-1}$ probe, amplitude ratio rises from approximately 1.961 to 9.806 and phase changes from $-78.69^\circ$ to $-11.31^\circ$. The output follows the input more closely at this frequency as the pole corner moves above it. The normalised model isolates the effect of increased bandwidth at fixed low-frequency gain.

The normalisation matters for engineering interpretation: varying $a$ in $K/(s+a)$ would change DC gain as well. Here the numerator is $Ka$, so the constant 20 dB low-frequency level is an intentional design constraint. The displayed 0.01–100 rad s$^{-1}$ band includes all moving corners and the probe frequency, with sufficient space to identify their limiting slopes.

For further analysis, compare left- and right-half-plane zeros at the same $b=5$ rad s$^{-1}$. Their opposite phase contributions produce different feedback behaviour despite equal magnitudes. Adding an integrator illustrates greater low-frequency gain and a $-90^\circ$ phase penalty. In that case, interpret the sinusoidal probe as a particular solution; it omits any offset retained from initial conditions. The GIF playback time is independent of the sinusoid's time axis.
## Python calculations
Calculate the complex frequency response of the normalised pole factor. The result at one frequency gives the amplitude ratio and phase used in the sinusoidal probe. The short frequency array also shows how those quantities change below and above the corner.
```python
import control as ct
import numpy as np

K, a = 10.0, 1.0  # DC gain; positive pole corner in rad/s.
# tf takes descending-power coefficients: Ka/(s+a) = K/(1+s/a).
system = ct.tf([K*a], [1, a])
# For a stable system, dcgain gives the response to a constant unit input.
final_value = float(ct.dcgain(system))
selected = 1.0  # Angular frequency in rad/s.
# evalfr evaluates G(s) at one complex point; 1j is Python's imaginary unit.
value = complex(ct.evalfr(system, 1j*selected))
amplitude_ratio = abs(value)
# angle gives the argument of a complex number; deg=True returns degrees.
phase_deg = np.angle(value, deg=True)
magnitude_db = 20*np.log10(amplitude_ratio)
# frequency_response returns magnitude ratios and phase in radians.
omega = np.array([0.1, 1.0, 10.0])
response = ct.frequency_response(system, omega)
ratios = response.magnitude.squeeze()
phases = np.rad2deg(response.phase.squeeze())
print(f"DC gain: {final_value:g}")
print(f"At {selected:g} rad/s: ratio={amplitude_ratio:.4f}, "
      f"magnitude={magnitude_db:.4f} dB, phase={phase_deg:.2f} degrees")
print("Columns: frequency (rad/s), magnitude (dB), phase (degrees)")
print(np.column_stack((omega, 20*np.log10(ratios), phases)))
```
At 1 rad s$^{-1}$ the complex value is $5-5j$, giving an amplitude ratio of 7.0711 and phase $-45^\circ$. Magnitude in dB is calculated with $20\log_{10}$ because the response is an amplitude ratio.
## MATLAB calculations
This equivalent calculation requires Control System Toolbox. MATLAB execution remains unverified in the Python development environment. The imaginary unit is written `1i`. Scalar powers use `^`; element-by-element powers of arrays use `.^`. MATLAB's `freqresp` returns complex values from which magnitude and phase are calculated.
```matlab
K = 10; a = 1; % DC gain; pole corner in rad/s.
% tf uses descending-power polynomial coefficients: Ka/(s+a).
G = tf(K*a, [1, a]);
% dcgain is the final output to a unit constant input for this stable G.
final_value = dcgain(G);
selected = 1; % Angular frequency in rad/s.
% evalfr evaluates the transfer function at s = j*selected.
value = evalfr(G, 1i*selected);
amplitude_ratio = abs(value);
% angle returns radians; rad2deg converts them to degrees.
phase_deg = rad2deg(angle(value));
magnitude_db = 20*log10(amplitude_ratio);

% freqresp evaluates G(j*omega); squeeze removes singleton dimensions.
omega = [0.1, 1, 10];
response = squeeze(freqresp(G, omega));
ratios = abs(response);
phases = rad2deg(angle(response));
fprintf('DC gain: %.3f\n', final_value);
fprintf('At %.1f rad/s: ratio=%.4f, magnitude=%.4f dB, phase=%.2f degrees\n', ...
        selected, amplitude_ratio, magnitude_db, phase_deg);
% (:) arranges each quantity in a column, giving one row per frequency.
disp('Columns: frequency (rad/s), magnitude (dB), phase (degrees)');
disp([omega(:), 20*log10(ratios(:)), phases(:)]);
```
## Further calculations
Repeat the calculation with $a=0.2$ and $a=5$ rad s$^{-1}$ while keeping $K=10$ and the probe at 1 rad s$^{-1}$. Compare the DC gain, probe amplitude, and phase with the endpoints of the animation.

Multiply the model by the normalised zero factor $1+s/b$ with $b=5$ rad s$^{-1}$, then replace it by $1-s/b$. Calculate the response at the same frequencies. Explain the equal magnitudes and the change in phase. Finally, include an integrator $1/s$ and identify its contribution to magnitude and phase.
