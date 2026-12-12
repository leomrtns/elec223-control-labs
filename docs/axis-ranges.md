# Axis ranges and animation interpretation

A useful engineering figure has to reveal the behaviour being investigated without hiding a slower failure. A short transient close-up and a long settling experiment answer different questions. All tutorial animations loop for **eight seconds**, pause for about a second at each endpoint, and keep their axes fixed across the parameter sweep. Eight seconds of playback is not eight seconds of physical simulation.

## How the views are checked

- Each frame recomputes the physical model. Curves are not blended between endpoint images.
- Every selected trajectory, response and changing readout is checked over the sweep. Response scales cover the relevant traces throughout the displayed interval, rather than rescaling at each frame to make a weak change appear large.
- Pole planes retain equal physical scales. A circle should remain a circle; arbitrary stretching would misrepresent damping geometry.
- Frequency plots concentrate on the poles, zeros and crossovers being discussed. Empty decades can make a real phase change look negligible.
- A close-up can trim distant construction guides or the unused part of a full root locus. The selected characteristic roots and the stability boundary must remain visible.
- Initial-condition experiments use separate output and hidden-state scales. A growing unobserved mode must not flatten the measured output into an unreadable line.
- Finite windows do not establish eventual settling. The displayed final error comes from a stable model's theoretical final value; a timing measure can remain unconfirmed when the plotted interval is too short.

The [generated manifest](assets/manifest.json) records the numerical settings and explicit ranges for every still and animation. Numerical range and GIF timing checks run alongside the tutorial calculations; representative frames are also inspected for labels and visible changes. These choices apply to the published examples, not every possible new plant or tuning.

## Activity-by-activity choices

| Experiment | Physical or frequency view | What the framing preserves |
|---|---|---|
| [Poles and time response](tutorials/poles.md) | 0–12 s; damping ratio 0.1–1.2 at natural frequency 2 rad/s | Conjugate poles merge and split; oscillation, overshoot and decay are visible. At damping 0.1 the approximate settling time is 20 s, so this animation deliberately does **not** claim every response has settled. |
| [Root locus](tutorials/root-locus.md) | Selected-root focus approximately Re(s) −3.6 to 0.6 and Im(s) ±1.9; response 0–4 s | Contains the complete selected K=0–8 trajectory, including the imaginary-axis crossing. Distant asymptote rays and unrelated high-gain locus segments can lie outside this close-up. A finite bounded-looking response is not proof that an unstable loop will settle. |
| [Bode construction](tutorials/bode.md) | 0.01–100 rad/s for pole corners 0.2–5 rad/s; sinusoidal probe at 1 rad/s | The moving corner, gain and phase changes have useful horizontal and vertical space. The time-domain panel retains several cycles for comparison of amplitude and phase. |
| [Compensation](tutorials/compensation.md) | 0.01–100 rad/s; lead animation response 0–3 s; static PI response 0–30 s | Includes target crossover 2 rad/s, maximum lead at 4 rad/s and all swept lead corners. Across this lead example, the slowest compensated or same-gain baseline settles in about 1.9 s. The separate PI still needs a longer view for its slow integral mode. |
| [Sampling](tutorials/sampling.md) | z-plane includes the entire unit circle and the forward-Euler endpoint z=−2; sampled response shows 0–15 s with actual amplitudes | Exact and numerical maps visibly separate as T changes from 0.5 to 3 s. The time close-up is labelled; later stable or boundary samples may lie outside it. Separately, explosive sequences have an explicitly shortened displayed sample count; later points are omitted, never clipped to a false finite amplitude. The aliasing still shows 0–0.1 s at 100 samples/s. |
| [State space](tutorials/state-space.md) | 0–4 s with separate measured-output and hidden-state axes | The GIF's hidden eigenvalue −0.8 to +0.8 produces an endpoint hidden state about 24.5, whereas the lecture still at +2 reaches about 2981. They therefore use different, explicitly stated state scales. The measured output remains readable in both. |

## Why the PID windows differ

All rows use the same mass–spring–damper plant, m=1 kg, b=10 N s/m and k=20 N/m, with a 1 m reference step from rest. See the [PID tutorial](tutorials/pid.md) for gains, equations, hardware interpretations and acceptance criteria.

| Controller experiment | Response window | Engineering reason |
|---|---|---|
| P, Kp=20→300 | 0–1 s | Shows the change in oscillation, rise and nonzero final displacement without an idle second half. |
| PD, Kp=300 and Kd=0→10 | 0–1 s | The slowest selected response settles in about 0.77 s. It reveals reduced overshoot while retaining the same 0.0625 m final error. |
| I, Ki=10→100 | 0–12 s | Shows integral error removal and the oscillatory cost of stronger gain; a one-second crop would hide much of the response. |
| D, Kd=5→50 | 0–20 s, plus a 0–1 s inset | The initial pulse and longer return towards zero both matter. The inset repeats the same numerical data at a shorter time scale. The final tracking error is 1 m, and normalized rise/settling/overshoot around a zero final output are undefined. |
| PI, Kp=30 and Ki=10→70 | 0–20 s | The low-integral-gain endpoint takes about 14.25 s to settle. A short crop would conceal its slow error removal. |
| ID, Ki=70 and Kd=0→30 | 0–20 s | Settling can lengthen to about 12.85 s even as overshoot falls. Both effects must remain visible. |
| PID, Kp=350, Ki=300 and Kd=0→50 | 0–2 s | The starting setting needs about 1.07 s to settle. Keeping two seconds avoids presenting a cropped response as fully settled. |

## Applying the method to a new design

First establish stability and an approximate time scale from the modes. Inspect a short view to compare rise and overshoot, then a longer view to test settling and error removal. In frequency response, include the lowest and highest relevant corner and extend far enough to judge the limiting slopes. In sampled systems, compare both pole magnitude and the sample sequence, retaining its sign.

If an interesting feature is pressed against an edge, expand the range and check it again. If most of the plot is empty, use a labelled close-up while retaining a longer or wider diagnostic view. Never infer “no change” from a poorly chosen zoom, or “good control” solely from an attractive close-up.
