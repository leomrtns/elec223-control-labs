# From analogue signals to digital samples
[All tutorials](../README.md) · [Sampling and the z-plane](sampling.md)
## Connection to the course
Lectures 10–13 connect a continuous signal to its sample sequence and to the signal produced by a zero-order hold. An engineer chooses a sampling rate from the frequencies that must be measured and from the bandwidth of the analogue input filter. The sample sequence can represent several continuous sinusoids, so its apparent frequency needs to be interpreted alongside those physical assumptions.

This activity follows a sine wave as its frequency increases through several sampling bands. The analogue curve, signed alias, sample points and held voltage share a time axis. Following the values at the dots explains how a rapidly varying analogue input can produce a slowly varying digital record.
## Equations
For a voltage amplitude $A$, frequency $f$ in Hz and phase $\varphi$ in radians,
$$
x(t)=A\sin(2\pi ft+\varphi),\qquad T=\frac1{f_s},\qquad x[n]=A\sin\left(2\pi\frac f{f_s}n+\varphi\right).
$$
The sampling rate $f_s$ is in samples/s. The digital angular frequency is $\Omega=2\pi f/f_s$ in rad/sample. At integer sample indices, adding $2\pi k$ to $\Omega$ leaves the sample sequence unchanged. A signed representative in the baseband is
$$
f_b=f-f_s\left\lfloor\frac f{f_s}+\frac12\right\rfloor,\qquad -\frac{f_s}{2}\leq f_b<\frac{f_s}{2}.
$$
It gives the same samples:
$$
x[n]=A\sin\left(2\pi\frac{f_b}{f_s}n+\varphi\right).
$$
A negative signed frequency expresses a phase reversal. A positive-frequency representation uses $|f_b|$ and phase $\pi-\varphi$, because $\sin(-\omega t+\varphi)=\sin(\omega t+\pi-\varphi)$. This sign matters for a sine wave. For $f=70$ Hz and $f_s=100$ samples/s, the signed alias is $-30$ Hz; at zero phase the corresponding positive 30 Hz sine has its sign reversed.

The zero-order hold retains the most recent sample over each interval:
$$
x_h(t)=x[n],\qquad nT\leq t<(n+1)T.
$$
At a sampling instant the held value changes to the new sample. The staircase therefore describes a particular intersample output. An analogue reconstruction filter can subsequently attenuate its high-frequency images.
## Engineering interpretation
Start by identifying the frequency range that carries useful information and the unwanted frequencies that can reach the sampler. Choose the sample rate and analogue anti-alias filter together. General reconstruction of a band-limited signal requires $f_s>2f_{\max}$, with practical allowance for the filter transition band. A converter or processor also introduces resolution, delay and timing constraints.

The examples use the following settings. The frequency sweep changes only $f$; each frame represents a separate sinusoid sampled under the same conditions.

| Quantity | Static example | Animated example |
|---|---|---|
| Amplitude $A$ | 1 V | 1 V |
| Sampling rate $f_s$ | 100 samples/s | 100 samples/s |
| Analogue frequency $f$ | 70 Hz | 10→220 Hz |
| Initial phase $\varphi$ | 0 rad | 0 rad |
| Physical time window | 0–0.1 s | 0–0.1 s |
| Playback | Still | Eight-second repeating parameter sweep |

![A 70 Hz sine and its signed alias share samples; the lower panel shows the zero-order hold](../assets/aliasing.png)

Check that every sample lies on both continuous curves in the upper panel. At the static setting, the 70 Hz sine and the $-30$ Hz sine agree at the sampling instants and differ between them. The lower panel shows how the same samples become a held voltage. Its horizontal segments last $T=0.01$ s, including the interval following the most recent available sample.

![A slow sweep of analogue frequency passes through several alias bands at a fixed sampling rate](../assets/aliasing.gif)

During the eight-second loop, the signed alias crosses the baseband repeatedly as $f$ increases. At $f=f_s$ and $f=2f_s$, all samples equal $A\sin\varphi$. At zero phase this sequence is zero even though the analogue input varies between measurements. Change the phase when studying these special frequencies: the resulting constant sequence demonstrates why phase belongs in the model. The playback duration is separate from the 0.1 s signal interval shown in each frame.

For a measurement design, identify the analogue frequencies that could produce an observed sample sequence and determine which the input filter admits. For a control design, also calculate the delay and phase contribution of the hold. The [sampling tutorial](sampling.md) develops hold phase and the mapping of continuous poles to discrete poles.
## Python calculations
The sample index $n$ is an integer. NumPy arrays allow the equation for $x[n]$ to be evaluated for every index together. `floor` selects the signed sampling band, and `searchsorted` locates the most recent sampling instant when evaluating a held output. The comments follow these operations so that the frequencies, phase and sampling rate can be changed independently.

```python
import numpy as np

# x(t) = A*sin(2*pi*f*t + phase): voltage, Hz and radians.
A, f, fs, phase = 1.0, 70.0, 100.0, 0.0
T = 1.0/fs
duration = 0.1
# Include every integer sampling index whose time lies within the window.
n = np.arange(int(np.floor(duration*fs)) + 1)
sample_time = n/fs
samples = A*np.sin(2*np.pi*f*sample_time + phase)

# Frequencies separated by an integer multiple of fs share these samples.
fb = f - fs*np.floor(f/fs + 0.5)
alias_samples = A*np.sin(2*np.pi*fb*sample_time + phase)
assert np.allclose(samples, alias_samples, atol=1e-12)
print("Signed alias (Hz):", fb)
print("Digital angular frequency (rad/sample):", 2*np.pi*f/fs)

# The hold uses the last measurement at or before each requested time.
requested_time = duration*np.array([0.0, 0.05, 0.1, 0.15, 1.0])
latest_index = np.searchsorted(sample_time, requested_time, side="right") - 1
held_voltage = samples[latest_index]
print("Held voltages (V):", held_voltage)
# The interval equation nT <= t < (n+1)T gives the same sample index.
interval_index = np.floor(requested_time*fs).astype(int)
assert np.allclose(held_voltage, samples[interval_index])
```

Study the effect of increasing $f$ while keeping $f_s$ fixed, then change $f_s$ while preserving the analogue signal. Predict the signed alias before calculating it. Finally set $f=100$ Hz and compare phase 0 with phase $\pi/4$; both sample sequences are constant, with different values.
## MATLAB calculations
MATLAB evaluates the sample equation element by element over the vector of sample times. `floor` selects the signed band, and `find(...,'last')` identifies the most recent sample for each requested time. These calculations use base MATLAB functions. The code was reviewed against the equations; execution was unavailable in this environment.

```matlab
% x(t) = A*sin(2*pi*f*t + phase): voltage, Hz and radians.
A = 1; f = 70; fs = 100; phase = 0;
T = 1/fs;
duration = 0.1;
% Include every integer sampling index whose time lies within the window.
n = 0:floor(duration*fs);
sampleTime = n/fs;
samples = A*sin(2*pi*f*sampleTime + phase);

% The signed baseband frequency preserves the complete sample sequence.
fb = f - fs*floor(f/fs + 0.5);
aliasSamples = A*sin(2*pi*fb*sampleTime + phase);
assert(max(abs(samples-aliasSamples)) < 1e-12);
fprintf('Signed alias: %.6f Hz\n', fb);
fprintf('Digital angular frequency: %.6f rad/sample\n', 2*pi*f/fs);

% For a hold, use the last sample at or before the requested time.
requestedTime = duration*[0 0.05 0.1 0.15 1];
heldVoltage = zeros(size(requestedTime));
for j = 1:numel(requestedTime)
    latestIndex = find(sampleTime <= requestedTime(j), 1, 'last');
    heldVoltage(j) = samples(latestIndex);
end
disp('Held voltages (V):'); disp(heldVoltage);
% nT <= t < (n+1)T gives n=floor(t*fs); MATLAB indices start at one.
intervalIndex = floor(requestedTime*fs) + 1;
assert(max(abs(heldVoltage-samples(intervalIndex))) < 1e-12);
```
