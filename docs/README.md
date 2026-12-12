# Recreate the control-lab calculations

These tutorials connect the seven Streamlit activities to the ELEC223 lectures. Each explains why the experiment matters, states its equations, gives a worked set of controls with a figure and animation, and recreates the calculations in **Python** and **MATLAB**. Try predicting the result before running the calculation or moving a control.

| Activity | Course connection | Recreate and investigate |
|---|---|---|
| [Physical models and PID](tutorials/pid.md) | Lectures 1–4 | Compare P, PI, PD and PID on a mass–spring–damper plant; measure rise, settling, overshoot and tracking error. |
| [Poles and time response](tutorials/poles.md) | Lectures 5–7 | Link damping and natural frequency to pole locations and time-domain responses. |
| [Root-locus construction](tutorials/root-locus.md) | Lectures 8–9 | Follow characteristic roots through breakaway and a stability boundary as gain changes. |
| [Bode construction](tutorials/bode.md) | Lecture 14 | Combine gain, pole, zero and integrator contributions; interpret one frequency in time. |
| [Margins and compensation](tutorials/compensation.md) | Lectures 9, 14–16 | Size PI, lead and lag controllers, reset crossover gain, then verify the full loop. |
| [Sampling and the z-plane](tutorials/sampling.md) | Lectures 10–13 | Recreate aliasing, hold phase loss, and stable or unstable numerical pole maps. |
| [State space and hidden modes](tutorials/state-space.md) | Lectures 4, 17–18 | Set initial states, distinguish internal stability from output behaviour, and test controllability/observability. |

## Run the app and Python examples

From the repository root, with Python 3.12 and [uv](https://docs.astral.sh/uv/) available:

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
uv run --no-project --python .venv/bin/python python -m streamlit run lecture_app.py
```

Run each tutorial's **complete Python block** from the repository root, either in an interactive Python session or after saving it as a `.py` file. The snippets import NumPy, Matplotlib, SciPy and `control` as needed. The PID tutorial also imports the app's `step_metrics` helper to reproduce its conservative settling check exactly. Python plots call `plt.show()`; an interactive Matplotlib backend opens them locally. In a headless cloud session, save a figure with `plt.savefig("example.png", dpi=160)` before `plt.show()`.

```bash
uv run --no-project --python .venv/bin/python python example.py
```

The Python blocks include numerical checks, and can all be run headlessly with:

```bash
uv run --no-project --python .venv/bin/python python scripts/check_docs.py
```

## MATLAB equivalents

Use MATLAB with **Control System Toolbox** for `tf`, `feedback`, `step`, `bode`, `margin`, `ss`, `ctrb`, `obsv` and `stepinfo`. Each MATLAB block is a complete example. The MATLAB snippets are written against public toolbox functions and reviewed against the equations; they have **not been executed in MATLAB** in this cloud environment. Do not assume Octave compatibility or identical last digits across numerical solvers.

Rise time is measured from 10% to 90% of the **theoretical final output**. Settling uses a 2% band about that output. Steady-state error compares final output with the position reference. In the app, settling is only reported when the displayed samples and a conservative remaining-transient bound support it. MATLAB's sampled `stepinfo` may report a value sooner: use a long enough window, provide the theoretical final value, and check stability separately. Overshoot and timing inferred from sampled curves are numerical estimates.

## Read the Docsify site

The Markdown files also work as ordinary source documents. To see navigation, highlighted Python/MATLAB and typeset equations, serve the site from the repository root:

```bash
python3 -m http.server 8000 --directory docs
```

Then open `http://localhost:8000` in your own browser. Docsify, MathJax, syntax highlighting and search load from `cdn.jsdelivr.net`, so the rendered site requires access to that CDN. The figures and GIFs are committed locally under `docs/assets/`. Stop animations or use the still images when motion is distracting; a GIF loops automatically when its page is open.

For GitHub Pages, the prepared source is branch `main`, folder `/docs`. A repository administrator can select that source under **Settings → Pages**. Adding these files does not enable or publish a Pages site by itself.

## Recreate the figures and animations

The images are generated from the app's numerical scene builders, not from manually interpolated curves or screenshots of unrelated examples:

```bash
uv run --no-project --python .venv/bin/python python scripts/generate_docs_assets.py
```

The generator also supports `--only pid` and `--stills-only`; use `--help` for the complete activity names. It writes the seven PNGs and seven GIFs referenced by the tutorials. Regeneration overwrites those generated files. GIFs are three-second parameter sweeps at 10 frames/s, with fixed axes, physical labels, equations and changing values. Playback time is separate from response time in seconds on a plot.

To make your own in the app, choose **Record GIF**, capture initial and final numerical settings of the same experiment, choose **3–8 seconds**, then create and download. Keep the model, input, controller family and overlays the same in both snapshots. A saved GIF can be inserted in Marp with an ordinary Markdown image:

```markdown
![Effect of derivative gain](assets/pid.gif)
```

## Conventions and limitations

- Feedback is unity **negative** feedback, unless a tutorial explicitly says otherwise.
- Transfer-function responses start from rest. The state-space tutorial deliberately uses nonzero initial conditions.
- Angular frequencies use rad/s; ordinary sampling frequencies use Hz, with $\omega=2\pi f$.
- Positive corner parameters denote pole/zero locations at negative real $s$, except the explicitly selected right-half-plane zero.
- The ideal linear models omit saturation, quantisation, measurement noise and derivative filters. Results demonstrate the stated model rather than hardware guarantees.
- A stable-looking output does not establish internal stability. Check complete characteristic roots or state eigenvalues, including modes hidden by cancellations.

The supplied notes sometimes use a different numerical plant to illustrate the same method. Tutorials identify the actual app plant and distinguish companion examples from exact lecture settings.
