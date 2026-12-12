# Axis ranges and animation interpretation
A useful engineering figure shows the behaviour being investigated and identifies any response tail outside its display interval. A transient close-up supports comparison of early motion; a longer calculation supports settling assessment. The control-response animations loop for **eight seconds**; the candidate-frequency animation uses **fifteen seconds**, including pauses at exact sample matches. All hold for one second at each endpoint and keep their axes fixed across the parameter sweep. The playback duration and the physical simulation interval are specified separately.
## How the software chooses ranges
Live plots start from the model data calculated over the selected physical-time window. Plotly determines the initial view from that data and its construction guides; interactive zoom allows closer inspection. This view can require adjustment when a new model or parameter range introduces a different time scale.

For a GIF, the exporter normally calculates common axis bounds from the union of model data and guide coordinates across all frames. Explicit scene ranges take precedence. The documentation generator supplies fixed viewports in its example recipes to make the figures reproducible. Their settings appear in the [generated manifest](assets/manifest.json) and can be changed in those recipes. Each new sweep requires a check that its chosen view resolves the relevant features and contains the selected trajectories.
## How the views are checked
- Each frame recomputes the physical model at its current parameter values.
- Selected trajectories, responses and changing readouts are checked over the sweep. Common response scales allow direct comparison of amplitudes within the displayed interval.
- Pole planes retain equal physical scales. A circle should remain a circle; arbitrary stretching would misrepresent damping geometry.
- Frequency plots concentrate on the poles, zeros and crossovers being discussed. Empty decades can make a real phase change look negligible.
- A close-up can trim distant construction guides or the unused part of a full root locus. The selected characteristic roots and the stability boundary must remain visible.
- Initial-condition experiments use separate output and hidden-state scales so that both the measured decay and any hidden growth remain readable.
- Final error comes from a stable model's theoretical final value. Timing estimates require an adequate calculation interval and a check of the remaining transient. A display close-up may end earlier than a numerical settling check; its endpoint alone provides insufficient evidence of settling.

The generated manifest records the numerical settings and explicit ranges for every still and animation. Numerical range and GIF timing checks run alongside the tutorial calculations; representative frames are also inspected for labels and visible changes. The published ranges were selected for these examples. New plants, gains and sweep endpoints can require different views.
## Activity-by-activity choices
| Experiment | Physical or frequency view | What the framing preserves |
|---|---|---|
| [Poles and time response](tutorials/poles.md) | 0–12 s; damping ratio 0.1–1.2 at natural frequency 2 rad/s | Conjugate poles merge and split; oscillation, overshoot and decay are visible. At damping 0.1 the approximate settling time is 20 s, extending beyond this display interval. |
| [Root locus](tutorials/root-locus.md) | Selected-root focus approximately Re(s) −3.6 to 0.6 and Im(s) ±1.9; response 0–4 s | Contains the complete selected K=0–8 trajectory, including the imaginary-axis crossing. Distant asymptote rays and high-gain locus segments can lie outside this close-up. The complete characteristic roots establish whether the transient decays or grows. |
| [Bode construction](tutorials/bode.md) | 0.01–100 rad/s for pole corners 0.2–5 rad/s; sinusoidal probe at 1 rad/s | The moving corner, gain and phase changes have useful horizontal and vertical space. The time-domain panel retains several cycles for comparison of amplitude and phase. |
| [Compensation](tutorials/compensation.md) | 0.01–100 rad/s; lead animation response 0–3 s; static PI response 0–30 s | Includes target crossover 2 rad/s, maximum lead at 4 rad/s and all swept lead corners. Across this lead example, the slowest compensated or same-gain baseline settles in about 1.9 s. The separate PI still shows its slow integral mode over 30 s. |
| [Sampling](tutorials/sampling.md) | z-plane includes the entire unit circle and the forward-Euler endpoint z=−2; sampled response shows 0–15 s with actual amplitudes | Exact and numerical maps separate as T changes from 0.5 to 3 s. The labelled close-up excludes some later stable or boundary samples. Explosive sequences additionally use a labelled reduction in displayed sample count, with the retained samples at their actual amplitudes. The aliasing still shows 0–0.1 s at 100 samples/s. |
| [State space](tutorials/state-space.md) | 0–4 s with separate measured-output and hidden-state axes | The GIF's hidden eigenvalue −0.8 to +0.8 produces an endpoint hidden state about 24.5, whereas the lecture still at +2 reaches about 2981. They therefore use different, explicitly stated state scales. The measured output remains readable in both. |
| [Lead, lag and PID](tutorials/lead-lag.md) | Lead comparison: 0–1 s, 5–50° at 10 rad/s. Lag comparison: 0–30 s, DC boost 2→20 at K=30 and z=0.2 rad/s. Controller Bode: 0.01–1000 rad/s for lead and 0.001–1000 rad/s for lag. | Both studies include a P baseline and fixed filtered PID. The lead close-up resolves the fast transient. The lag study needs its longer interval: 2% settling increases from about 14.10 to 23.09 s. Each GIF plays for 8 s, independently of its response interval. |
| [Analogue to digital](tutorials/aliasing.md) | One plot: 0–0.1 s and ±1.15 V. Reference 70 Hz, candidate 20→140 Hz, sampling 100 samples/s, both phases π/2. | The reference, its samples and its hold stay fixed. Every candidate sample is shown. The 15 s loop pauses at 30 and 130 Hz aliases and at the identical 70 Hz signal; other frequencies expose differences. |
## Why the PID windows differ
All rows use the same mass–spring–damper plant, m=1 kg, b=10 N s/m and k=20 N/m, with a 1 m reference step from rest. See the [PID tutorial](tutorials/pid.md) for gains, equations, hardware interpretations and acceptance criteria.

| Controller experiment | Response window | Engineering reason |
|---|---|---|
| P, Kp=20→300 | 0–1 s | Shows the change in rise, oscillation and nonzero final displacement. |
| PD, Kp=300 and Kd=0→10 | 0–1 s | The slowest selected response settles in about 0.77 s. It reveals reduced overshoot while retaining the same 0.0625 m final error. |
| I, Ki=10→100 | 0–8 s | Shows integral error removal and the oscillatory transient at stronger gain. A longer calculation can be used to certify the remaining tail. |
| D, Kd=5→50 | 0–10 s, plus a 0–1 s inset | Shows the initial pulse and slower return towards zero. The inset repeats the same numerical data at a shorter time scale. The final tracking error is 1 m; normalised rise, settling and overshoot around a zero final output are undefined. |
| PI, Kp=30 and Ki=10→70 | 0–12 s | Shows the change in the error-removal tail. The low-gain endpoint retains a residual beyond the displayed interval; a longer numerical run supports its settling assessment. |
| ID, Ki=70 and Kd=0→30 | 0–12 s | Shows reduced overshoot alongside slower decay at stronger derivative gain. The slowest tail continues beyond this close-up. |
| PID, Kp=350, Ki=300 and Kd=0→50 | 0–1 s | Resolves the fast rise and overshoot. Some gain settings retain a residual after 1 s; numerical settling checks can use a longer interval. |
## Applying the method to a new design
First establish stability and an approximate time scale from the modes. Inspect a short view to compare rise and overshoot, then a longer view to test settling and error removal. In frequency response, include the lowest and highest relevant corner and extend far enough to judge the limiting slopes. In sampled systems, compare both pole magnitude and the sample sequence, retaining its sign.

If an important feature reaches an edge, expand the range and inspect it again. When most of the plot is empty, a labelled close-up can improve resolution alongside a longer or wider diagnostic view. Relate conclusions to the equations, stability checks and stated display interval.
