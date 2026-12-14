# Recreate the control-lab calculations
These tutorials connect the activities to the ELEC223 lectures. Each explains why the experiment matters, states its equations, and uses figures, parameter tables and animations to develop an **engineering method**. The commented Python and MATLAB calculations are material for studying how equations become numerical models. Predict how a change in the plant or controller should affect the result before testing it.

| Activity | Course connection | Recreate and investigate |
|---|---|---|
| [Physical models and PID](tutorials/pid.md) | Lectures 1–4 | Investigate all seven P/I/D combinations, circuit and firmware parameters, transient performance and zero-error tracking. |
| [Poles and time response](tutorials/poles.md) | Lectures 5–7 | Link damping and natural frequency to pole locations and time-domain responses. |
| [Root-locus construction](tutorials/root-locus.md) | Lectures 8–9 | Follow characteristic roots through breakaway and a stability boundary as gain changes. |
| [Bode construction](tutorials/bode.md) | Lecture 14 | Combine gain, pole, zero and integrator contributions; interpret one frequency in time. |
| [Margins and compensation](tutorials/compensation.md) | Lectures 9, 14–16 | Size PI, lead and lag controllers, reset crossover gain, then verify the full loop. |
| [Bode margin design](tutorials/margin-design.md) | Lectures 9, 14–16 | Follow both margins against a fixed baseline and compare designs that preserve step error or crossover. |
| [Lead–lag ramp tracking](tutorials/lead-lag-ramp.md) | Lecture 16 | Hold crossover at 2 rad/s while meeting both margins and the ramp error target. |
| [Sampling and the z-plane](tutorials/sampling.md) | Lectures 10–13 | Recreate aliasing, hold phase loss, and stable or unstable numerical pole maps. |
| [Sampled feedback](tutorials/sampled-feedback.md) | Lectures 12–13 and the 18 March provisional session | Compare continuous feedback with exact held commands and a one-tick delay. |
| [State space and hidden modes](tutorials/state-space.md) | Lectures 4, 17–18 | Set initial states, distinguish internal stability from output behaviour, and test controllability/observability. |
| [Observer and state feedback](tutorials/observer.md) | Lecture 18 | Assign controller and observer poles and reconstruct velocity from measured position. |
| [Lead, lag and PID](tutorials/lead-lag.md) | Lectures 9, 14–16 | Compare step responses on a common plant and relate lead to filtered PD and lag to leaky integral action. |
| [Analogue signals and aliasing](tutorials/aliasing.md) | Lectures 10–13 | Compare candidate frequencies against fixed reference samples and a common zero-order hold. |
## Use each figure as engineering evidence
The engineering interpretation sections develop a method for using each result:

1. Specify the plant, feedback sign, input, output units and initial state. Decide what acceptable tracking, damping, error or bandwidth would mean for that experiment.
2. Predict the change in poles, frequency response or sampled behaviour before varying one parameter. Retain a meaningful baseline under the same input.
3. Read the entire relationship: a faster rise can accompany larger overshoot; a decaying measured output can coexist with an unstable internal state; a visually smooth waveform can be an alias.
4. Check stability and the conditions behind a final-value or settling claim. Assess the transient over a sufficiently long interval and inspect its remaining tail.
5. Assess actuator, sensor, noise, sampling and implementation constraints alongside the ideal model. The model assumptions define which hardware effects require further analysis.

Each worked example states its settings in a compact table. [Axis and animation choices](axis-ranges.md) explain which views emphasise the relevant motion and which require a longer physical-time window.
## Study the Python calculations
From the repository root, with Python 3.12 and [uv](https://docs.astral.sh/uv/) available:

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
uv run --no-project --python .venv/bin/python python -m streamlit run lecture_app.py
```

Read each calculation beside its equations. The comments explain how the functions represent a plant, close a feedback loop, simulate a response or extract a physical measure. In Python, `import control as ct` gives the control library the short name `ct`. NumPy supplies numerical arrays and time grids. A polynomial coefficient array lists terms in descending powers of the variable. Change one physical parameter or controller gain, predict the result and compare the calculation with that prediction.

The self-contained examples can be executed in the prepared environment, including after saving a calculation as a `.py` file. Public functions such as `control.step_info` return named response measures that can be examined individually. The figures and animations provide the context for interpreting these numerical results.

```bash
uv run --no-project --python .venv/bin/python python example.py
```

The Python blocks include numerical checks, and can all be run headlessly with:

```bash
uv run --no-project --python .venv/bin/python python scripts/check_docs.py
```
## MATLAB equivalents
Use MATLAB with **Control System Toolbox** for `tf`, `feedback`, `step`, `bode`, `margin`, `ss`, `ctrb`, `obsv` and `stepinfo`. Each MATLAB block is a complete example using public toolbox functions. The snippets have been reviewed against the equations and remain **unexecuted in MATLAB** in this cloud environment. Numerical solvers can differ in their last digits; Octave compatibility requires separate verification.

Rise time spans the first 10% and 90% crossings of the **total change from initial to theoretical final output**. Settling requires the response to enter and remain within a stated band about the final output; a 2% band has half-width 0.02 times that total change, and 5% is another common criterion. The step examples start from rest, so their initial output is zero. Steady-state error compares final output with the position reference.

The app reports settling when the calculated samples and a conservative remaining-transient bound support it. Public `control.step_info` and MATLAB `stepinfo` use sampled-response criteria and can therefore give different timing estimates. Provide the theoretical final value, use a sufficiently long calculation interval and check stability separately.

A published close-up can show a shorter interval than the calculation used for a numerical timing check; the figure settings and range manifest record its display interval.
## Read the Docsify site
GitHub’s rendered Markdown and the Docsify site both typeset display equations. The raw Markdown view shows their TeX source. The Markdown files also work as ordinary source documents. To see navigation, highlighted Python/MATLAB and typeset equations, serve the site from the repository root:

```bash
python3 -m http.server 8000 --directory docs
```

Then open `http://localhost:8000` in your own browser. Docsify, MathJax, syntax highlighting and search load from `cdn.jsdelivr.net`, so the rendered site requires access to that CDN. The figures and GIFs are committed locally under `docs/assets/`. Stop animations or use the still images when motion is distracting; a GIF loops automatically when its page is open.

For GitHub Pages, the prepared source is branch `main`, folder `/docs`. A repository administrator can enable that source under **Settings → Pages**.
## Recreate the figures and animations
The image generator evaluates the app's numerical scene builders at each parameter setting:

```bash
uv run --no-project --python .venv/bin/python python scripts/generate_docs_assets.py
```

The generator also supports `--only pid pid-pi` and `--stills-only`; use `--help` for the complete example names. It writes 25 PNG/GIF pairs and the Lecture 16 step-response still, including all seven PID term combinations, three Bode margin designs, and a candidate-frequency sweep against fixed reference samples. The [parameter and range manifest](assets/manifest.json) records their settings. Regeneration overwrites those generated files. Most sweeps loop over **eight seconds**. The Lecture 14 gain sweep uses **ten seconds** with pauses at K=5 and K=10. The aliasing GIF uses **fifteen seconds** and pauses at exact sample matches. All use five frames/s during movement and a one-second hold at each endpoint. Axes remain fixed across each sweep. Playback duration and physical response interval are specified independently. The P, PD and PID close-ups show 0–1 s; I shows 0–8 s, D 0–10 s with a 1 s inset, and PI and ID 0–12 s. [Axis and animation choices](axis-ranges.md) describe the transient features and remaining tails in these views.

The app is an optional way to explore the same model. To make your own export there, use **Record GIF** to capture two numerical settings of the same experiment and create/download the result; its playback duration defaults to eight seconds, or fifteen seconds for the analogue-to-digital activity, and includes endpoint pauses. Keep the model, input, controller family and overlays the same in both snapshots. A saved GIF can be inserted in Marp with an ordinary Markdown image:

```markdown
![Effect of derivative gain](assets/pid.gif)
```
## Conventions and limitations
- Feedback is unity **negative** feedback, unless a tutorial explicitly says otherwise.
- Transfer-function responses start from rest. The state-space tutorial deliberately uses nonzero initial conditions.
- Angular frequencies use rad/s; ordinary sampling frequencies use Hz, with $\omega=2\pi f$.
- Positive corner parameters denote pole/zero locations at negative real $s$, except the explicitly selected right-half-plane zero.
- The linear models specify their treatment of derivative filtering. Hardware design also requires assessment of saturation, quantisation, sensor noise and actuator limits.
- Assess internal stability using the complete characteristic roots or state eigenvalues, including modes hidden from a measured output by cancellations.

The supplied notes sometimes use a different numerical plant to illustrate the same method. Tutorials identify the actual app plant and distinguish companion examples from exact lecture settings.
