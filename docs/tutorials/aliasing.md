# Which continuous signals share the same samples?
[All tutorials](../README.md) · [Sampling and the z-plane](sampling.md)
## Connection to the course
Lectures 10–13 connect a continuous signal to its samples and to the output of a zero-order hold. A digital measurement can correspond to several continuous signals. An engineer therefore needs information about the analogue signal bandwidth and the input filter when interpreting a sampled record.

This activity keeps a reference waveform, its samples and its held output fixed. A second waveform changes frequency. Comparing the two values at every sampling instant shows which candidate frequencies could produce the same digital record.
## Equations
The reference and candidate voltages are
<!-- -->
$$
x_r(t)=A\sin(2\pi f_rt+\varphi_r),\qquad x_c(t)=A\sin(2\pi f_ct+\varphi_c).
$$
<!-- -->
Amplitude $A$ is in V, frequencies $f_r$ and $f_c$ are in Hz, and phases are in radians. With sampling rate $f_s$ in samples/s and period $T=1/f_s$,
<!-- -->
$$
x_r[n]=A\sin\left(2\pi\frac{f_r}{f_s}n+\varphi_r\right),\qquad x_c[n]=A\sin\left(2\pi\frac{f_c}{f_s}n+\varphi_c\right).
$$
<!-- -->
Two signals are indistinguishable from their samples when $x_c[n]=x_r[n]$ for every integer $n$. A distinct continuous signal that satisfies this condition is an alias. For a sinusoid whose sampled frequency is away from DC and the Nyquist boundary, the following equivalent frequency and phase conditions describe the two possibilities:
<!-- -->
$$
\begin{aligned}
f_c&=f_r+kf_s, &\varphi_c&=\varphi_r+2\pi\ell,\\
f_c&=-f_r+kf_s, &\varphi_c&=\pi-\varphi_r+2\pi\ell,
\end{aligned}\qquad k,\ell\in\mathbb Z.
$$
<!-- -->
The second condition includes the phase reversal of a sine wave. At a shared phase of $\pi/2$, both signals are cosines and the reflected-frequency condition preserves that phase. This choice makes lower- and higher-frequency aliases visible in one frequency sweep. At zero phase, a positive 30 Hz sine has the opposite sample signs to a 70 Hz sine at 100 samples/s; their phases would need to differ by $\pi$.

The reference zero-order hold uses the most recent reference sample:
<!-- -->
$$
x_h(t)=x_r[n],\qquad nT\leq t<(n+1)T.
$$
<!-- -->
The hold changes at a sampling instant and remains constant until the next update. A candidate's continuous curve can cross this staircase between updates. Those crossings have no role in the sampling test: compare $x_c(nT)$ with $x_r[n]$ at the specified sampling instants.
## Engineering interpretation
Choose the useful signal band and the analogue anti-alias filter before interpreting samples as a unique continuous signal. Reconstruction of a general band-limited signal requires $f_s>2f_{\max}$, with practical allowance for the filter transition band. A zero-order hold produces a staircase from the measured values; an analogue reconstruction filter can subsequently attenuate its frequency images.

| Quantity | Static example | Animated example |
|---|---|---|
| Reference frequency $f_r$ | 70 Hz | Fixed at 70 Hz |
| Candidate frequency $f_c$ | 30 Hz | 20→140 Hz |
| Sampling rate $f_s$ | 100 samples/s | Fixed at 100 samples/s |
| Amplitude $A$ | 1 V | 1 V |
| Reference and candidate phases | $\pi/2$ rad | Both fixed at $\pi/2$ rad |
| Physical time window | 0–0.1 s | Fixed at 0–0.1 s |
| Playback | Still | 15 s loop, with pauses at exact matches |

![A fixed 70 Hz reference and a 30 Hz candidate share every sample and the same held values](../assets/aliasing.png)

The blue reference, its filled sample dots and its held output remain fixed. The red candidate has an open dot at every sampling instant. When its samples differ, vertical segments join the two sampled values and make the discrepancy visible. The candidate becomes thicker at an exact sample match. The figure therefore shows both agreement and disagreement against a common reference.

![The candidate frequency increases while the reference samples and hold remain fixed, pausing at exact matches](../assets/aliasing.gif)

The 15 s animation pauses at 30, 70 and 130 Hz. At 30 and 130 Hz, distinct continuous signals give the same samples as the 70 Hz reference. At 70 Hz, the candidate is the reference signal itself. Frequencies between these settings generally give different samples, even when a few dots happen to overlap. A finite figure supports inspection of the displayed samples; the frequency and phase conditions establish equality for the complete sequence.

Keep the sampling rate and reference fixed while investigating candidate frequency. Predict the next exact match, then compare all sample dots. Change the candidate phase separately to test why frequency alone is insufficient for a sine wave. Finally decide which of the indistinguishable analogue signals an input filter would admit. The [sampling tutorial](sampling.md) develops the hold's phase contribution and the mapping of continuous poles to discrete poles.
## Python calculations
NumPy evaluates the sinusoidal equations for an array of integer sample indices. This calculation compares one candidate with a fixed reference and evaluates the reference hold. The printed residual concerns the finite window; the frequency and phase equations above provide the test for the complete sequence.

```python
import numpy as np

# Voltages x_r(t) and x_c(t): amplitude in V, frequencies in Hz, phases in rad.
A, fr, fc, fs = 1.0, 70.0, 30.0, 100.0
phase_r = phase_c = np.pi/2  # sin(theta + pi/2) = cos(theta).
T, duration = 1/fs, 0.1
# n is an integer index; n*T gives the time of each measurement.
n = np.arange(int(np.floor(duration*fs)) + 1)
sample_time = n*T
reference_samples = A*np.sin(2*np.pi*fr*sample_time + phase_r)
candidate_samples = A*np.sin(2*np.pi*fc*sample_time + phase_c)
difference = candidate_samples - reference_samples
print("Largest displayed sample difference (V):", np.max(np.abs(difference)))
print("Displayed samples agree:", np.allclose(difference, 0, atol=1e-12))

# The hold always uses reference samples, independently of the candidate.
requested_time = duration*np.array([0, 0.05, 0.1, 0.15, 1])
# searchsorted(..., side='right') includes a new sample at its own instant.
latest_index = np.searchsorted(sample_time, requested_time, side="right") - 1
held_voltage = reference_samples[latest_index]
print("Reference held voltages (V):", held_voltage)
```

First change $f_c$ to 40 Hz and then to 130 Hz. Explain the sample differences using the frequency and phase conditions. Retain $f_c=30$ Hz and set both phases to zero; then change only the candidate phase to $\pi$. In each case, predict the result before evaluating the arrays. Changing the candidate must leave `reference_samples` and `held_voltage` unchanged.
## MATLAB calculations
These calculations use base MATLAB functions. Arrays contain the sample indices and voltages. `find(...,'last')` selects the most recent reference measurement when evaluating the hold. The code was reviewed against the equations; execution was unavailable in this environment.

```matlab
% Voltages x_r(t) and x_c(t): V, Hz and radians.
A = 1; fr = 70; fc = 30; fs = 100;
phase_r = pi/2; phase_c = pi/2; % Both waveforms are cosine-equivalent.
T = 1/fs; duration = 0.1;
% Integer indices locate every measurement within the time window.
n = 0:floor(duration*fs);
sample_time = n*T;
reference_samples = A*sin(2*pi*fr*sample_time + phase_r);
candidate_samples = A*sin(2*pi*fc*sample_time + phase_c);
difference = candidate_samples-reference_samples;
disp('Largest displayed sample difference (V):'); disp(max(abs(difference)));
disp('Displayed samples agree:'); disp(all(abs(difference) < 1e-12));

% Evaluate the held reference, independently of candidate frequency or phase.
requested_time = duration*[0 0.05 0.1 0.15 1];
held_voltage = zeros(size(requested_time));
for j = 1:numel(requested_time)
    % 'last' selects the latest measurement at or before the requested time.
    latest_index = find(sample_time <= requested_time(j), 1, 'last');
    held_voltage(j) = reference_samples(latest_index);
end
disp('Reference held voltages (V):'); disp(held_voltage);
```
