# Lecture examples and activity review

The review uses the six supplied `261211.lectnotes.*.md` documents covering
lectures 1–18. Their worked examples and conventions were checked against the
numerical models and used to select the classroom experiments below.

| Lecture material | Activity and useful classroom experiment | Review outcome |
|---|---|---|
| 1: mass–spring–damper P, PI, PD and PID tuning; 2–4: model to transfer function | **Physical models and PID**: overlay the lecture controllers, select any P/I/D term combination, then change mass, damping, stiffness and individual gains | Exact lecture presets and equations are retained. Numerical 10–90% rise time, 2% settling time, observed overshoot and theoretical steady-state error appear in readouts, a comparison table and GIFs. Rise crossings and settling guides are plotted. Short windows and undefined measures are distinguished. Input units distinguish an open-loop force step from a closed-loop position-reference step. Integral gain can cross a stability boundary. Ideal derivative limitations and absence of saturation are explicit. |
| 4: nonzero initial conditions; 17: physical states | **State space and hidden modes**, mass–spring–damper experiment: vary initial displacement and velocity independently of constant force | Added the physical state matrices, units, eigenvalues, initial conditions and two state traces. Zero damping allows sustained oscillation; changing mass/stiffness moves the natural frequency. |
| 5–7: real and complex poles, damping, overshoot, settling | **Poles and time response**: hold natural frequency, damping ratio or real part constant; cross critical damping; move a real pole across zero | Existing activity retained, with a parameter glossary and pole formula. The same-real-part comparison remains underdamped. The fixed numerator of the first-order model is stated, because DC gain changes with the decay rate. |
| 8: root-locus rules, finite zeros, breakaway and imaginary-axis crossing | **Root-locus construction**: use K=0, 1 for the two-pole breakaway; K=6 for the three-pole stability crossing; test a candidate pole | Existing six examples retained. The app states the characteristic polynomial, unity negative-feedback convention and finite locus range. Gain ranges include both sides of the worked transitions. Construction guides and candidate tests remain available. |
| 9, 14–16: phase/gain margins and PI, lead, lag design | **Margins and compensation**: compare PI zero placement, 30° lead centred at 4 rad/s, lag boost 10; disable automatic gain and cross K=6 in the three-pole plant | Existing activity retained with explicit L, T and S equations, zero/pole conventions and the role of automatic gain. Crossover and lead-centre ranges expanded to 30 rad/s. Complete characteristic roots provide the stability assessment alongside all finite crossover margins. |
| 10–12: integration rules and pole maps | **Sampling and the z-plane**, continuous-pole experiment: fix a=1 and move T through 0.5, 2 and 3 s | Existing exact, forward/backward Euler and trapezoidal maps retained. The recurrence, initial state and zero input are explicit. The control crosses the forward-Euler boundary aT=2. A labelled reduction in displayed sample count keeps growing-mode amplitudes readable; retained samples have their actual calculated values. |
| 13: aliasing and hold phase | **Sampling and the z-plane**, aliasing experiment: compare 70 Hz with 30 Hz at 100 samples/s; vary sampling frequency; reveal the hold | Existing experiment retained, with sampled-signal/alias equations and the distinction between Hz and rad/s. Sampling ranges cross the Nyquist boundary. The hold trace shows the piecewise-constant samples between updates. |
| 14: Bode construction from factors, 15: sinusoidal interpretation | **Bode construction**: move corners, reflect a zero into the right half-plane, add an integrator, probe a sinusoid | Gain and corner ranges expanded to 0.1–100; probe range expanded to 0.001–1000 rad/s. The app explains DC-normalised factors and signed zero locations. Phase and magnitude approximations stay optional. |
| 17–18: internal modes, controllability and observability | **State space and hidden modes**, hidden-mode experiment: reproduce A=diag(−1,2), B=[1,0]ᵀ, C=[1,0], then couple the second state to the input and sensor | Added the hidden unstable state and both rank tests. Output and hidden-state traces have separate scales. At the repeated eigenvalue λ₂=−1, both rank matrices remain rank one even with both couplings nonzero. |

## Recording experiments

The same model parameters feed the live activities and their GIF scenes. Use
snapshots of one configuration to sweep numeric parameters. Use separate
recordings for changes of model, controller family or other discrete choices.
Parameter values,
trace labels and physical axis labels belong in the exported figures. Suitable
slide animations include:

- PID: increase integral gain at fixed proportional gain and show the change in
  final error and transient response.
- Poles: sweep ζ from 0.1 to 1.5 at fixed ωₙ, or ωₙ at fixed ζ.
- Root locus: sweep K from 0 to 10 in the three-pole stability example, crossing 6.
- Bode: move a corner by a decade, retaining the same factors and probe frequency.
- Compensation: vary lead phase or PI zero with automatic crossover gain enabled.
- Sampling: sweep T from 0.5 to 3 s for a=1, or move f across fₛ/2.
- State space: move λ₂ through zero with an initially excited second state, then
  make a separate recording varying sensor coupling to reveal the growing mode.

Initial and final recording snapshots specify parameter selections. The
state-space experiment additionally exposes the physical initial state x(0).
The thirteen published examples each loop over eight seconds with a one-second
hold at both endpoints. Physical response intervals and parameter settings are
recorded in the [range guide](docs/axis-ranges.md) and generated manifest.

## Validation and remaining teaching opportunities

Numerical tests check the lecture PID transfer-function coefficients and final
values, instability at excessive integral gain, hidden-state growth, state-space
rank changes, and response labels that change with parameters. Existing tests
continue to cover root-locus crossings, compensator normalisations, aliases and
interactive boundary cases. Streamlit tests exercise the new configurations and
changed control ranges.

Further exercises suggested by the notes include block-diagram reduction, partial
fractions, RLC multiple-output models, sampled matrix coefficients, state-feedback
pole assignment and observers. The implemented activities focus on the experiments
listed above, where a parameter change reveals a specific graphical relationship.
