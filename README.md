# ELEC223 Interactive Control Labs
Streamlit activities for graphical interpretation in the ELEC223 lectures. The examples follow the supplied lecture notes and the slide decks in `../elec223-control-systems-marp/`. Each activity includes its numerical model and runs independently of that slide checkout. Activities begin with a prediction and offer controls for a specific relationship. Plots support zooming, hovering and PNG export; recording mode produces labelled GIFs for Marp slides.
## Run the course application
Install [uv](https://docs.astral.sh/uv/getting-started/installation/) as needed. From the repository root:

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
uv run --no-project --python .venv/bin/python python -m streamlit run lecture_app.py
```

`uv` manages the environment and package installation; Python dependencies live in `.venv`. The commands use its interpreter directly. An application-only installation uses `requirements.txt`; `requirements-dev.txt` also supplies the test runner. Run the final command again on later visits with the prepared environment. The Conda environment in `environment.yml` provides another installation option.

Dependencies declare minimum supported releases. `requirements-tested.txt` records a historical verification environment; normal installation uses `requirements.txt` or `requirements-dev.txt`. The app uses public numerical APIs, and the chart adapter detects the available Streamlit sizing API. Run the verification suite after dependency upgrades to assess compatibility with the installed releases.

The CI workflow exercises both the minimum supported Streamlit release and the latest compatible releases with the existing numerical and application tests.

For the cloud environment, keep uv's cache on the same filesystem so it can share package files with `.venv` through hardlinks:

```bash
export UV_CACHE_DIR="$PWD/.cache/uv"
export MPLCONFIGDIR="$PWD/.cache/matplotlib"
export PYTHONDONTWRITEBYTECODE=1
uv pip install --link-mode=hardlink --python .venv/bin/python -r requirements-dev.txt
```

The last variable avoids retaining Python bytecode and trades a little startup time for disk space. uv also skips bytecode precompilation by default. The environment reuses the system's Python interpreter and resolves an isolated package dependency set. A shared cache and hardlinks can reduce duplicate storage; Streamlit and the numerical libraries account for most installed package data. The application runs locally with these Python dependencies, without a database or application credentials.
## Activities and lecture alignment
| Activity | Lectures | Graphical relationship | Standalone application |
|---|---|---|---|
| Poles and time response | 5–7 | Compare fixed natural frequency, damping ratio or real part; link poles to step and impulse responses | `poles_app.py` |
| Root-locus construction | 8 | Follow lecture examples from start points through breakaway and imaginary-axis crossing; test candidate poles | `root_locus_app.py` |
| Bode construction | 14 | Add individual gain, pole, zero and integrator contributions; compare exact magnitude with asymptotes; probe a sinusoid | `bode_app.py` |
| Margins and compensation | 9, 14–16 | Set PI, lead or lag parameters, reset gain at crossover, then inspect all margins, characteristic roots and step response | `compensation_app.py` |
| Bode margin design | 14–16 | Compare both margins as lead or lag changes, then cascade lead and lag to recover unit-ramp accuracy at fixed crossover | `margin_design_app.py` |
| Sampling and the z-plane | 10–13 | Compare integration rules with the exact pole map; demonstrate aliasing, held samples and hold phase loss | `sampling_app.py` |
| Sampled feedback | 12–13 | Compare continuous feedback, exact held commands and a one-tick delay in the z-plane and time domain | `sampled_feedback_app.py` |
| Physical models and PID | 1–4 | Tune all P/I/D term combinations on the mass–spring–damper plant; overlay lecture presets and compare rise time, settling time, overshoot and steady-state error | Course application |
| State space and hidden modes | 4, 17–18 | Set physical initial conditions, expose a hidden unstable state, and vary controllability/observability | Course application |
| Observer and state feedback | 18 | Set controller and observer poles and compare true and estimated velocity using position measurements | `observer_app.py` |
| Lead, lag and PID | 9, 14–16 | Compare controllers on the mass–spring–damper plant; relate lead to filtered PD and lag to leaky integral action | `lead_lag_app.py` |
| Analogue to digital | 10–13 | Compare a changing candidate sine with a fixed reference, sample dots and zero-order hold | `analogue_digital_app.py` |

Run any standalone application by replacing `lecture_app.py` in the command above with its filename. The original root-locus and Bode entry points now open the corresponding lecture activities. The original numerical helper modules remain available.
## Classroom use
See [TEACHING.md](TEACHING.md) for prompts, worked settings and interpretation notes. The course application collects the activities in a sidebar; standalone entry points keep navigation out of the way during a single lecture.

Feedback examples use unity negative feedback and start from rest; the state-space activity explicitly exposes nonzero initial conditions. Frequency axes use rad s⁻¹ except for the aliasing experiment, where frequencies use Hz. Stability is checked using the complete characteristic polynomial or state matrix. The numerical locus covers the finite gain interval shown in its control; asymptotes indicate its behaviour towards infinity. Transfer-function responses with rapidly growing modes use a shorter plotted interval, labelled on the figure, to keep values finite.

See [LECTURE_REVIEW.md](LECTURE_REVIEW.md) for the review of all six supplied lecture-note documents, activity improvements, and suggested classroom experiments.
## Study the calculations
The [Docsify tutorials](docs/README.md) cover all activities with course context, equations, worked settings, labelled figures and GIFs, and commented Python and MATLAB calculations. The comments explain how library functions represent the equations, check stability and calculate response measures. Students can study and modify these models to investigate other plants. To read the tutorials as a site, run `python3 -m http.server 8000 --directory docs` from this repository and open `http://localhost:8000` in your browser. The rendered site uses CDN-hosted Docsify and MathJax; the tutorial Markdown and media are kept in the repository.

Run `uv run --no-project --python .venv/bin/python python scripts/check_docs.py` to execute all tutorial Python examples and check local media and links. MATLAB examples require Control System Toolbox; they have been reviewed against the equations and remain unexecuted in MATLAB in this environment. See the documentation home page for asset regeneration and optional GitHub Pages setup.
## Export an animated GIF for Marp
1. Open an activity and choose **Record GIF** under **Mode** in the sidebar.
2. Set the controls and click **Capture initial state**.
3. Move one or more numerical controls, then click **Capture final state**.
4. Choose **GIF duration (s)** between **3 and 15 seconds**, then **Create GIF**.
5. Review the preview and **Download GIF**. Put it alongside your Marp slides:

   ```markdown
   ![Poles moving as damping increases](poles.gif)
   ```

Both snapshots must use the same model, experiment, controller family, input and display options. Use separate GIFs when switching equations, for example PI to lead or first order to second order. Captures belong to their activity and remain available as you adjust the controls. Capturing either state again invalidates the previous export. Changing playback duration requires generating again.

Frames recompute the numerical model at interpolated control values. The slower aliasing sweep pauses at exact sample matches. Automatic crossover gain and constrained comparison parameters are recalculated for each frame. The exported 1280 × 720 looping GIF defaults to eight seconds, or fifteen seconds for the analogue-to-digital activity. It changes at five frames/s and holds for one second at each endpoint. Physical axis labels, trace legends, the model equation and current swept parameter values remain visible. GIF playback, the response's physical-time interval and the state initial conditions are specified independently.

Live plot ranges follow the calculated model data and selected response interval. GIF export normally uses the union of all frames to choose common axis bounds; explicit scene ranges take precedence. The documentation recipes specify reproducible views, including 0–1 s P, PD and PID close-ups and longer integral-response intervals. A close-up can end before a response tail has settled. A longer calculation supports that settling check. Adjust the recipe ranges or response interval for a new design and inspect the full sweep; [axis and animation choices](docs/axis-ranges.md) explain the published views.

Rendering runs locally with Matplotlib and Pillow. Generation takes longer for multi-panel frequency-response activities. The raster export preserves the lecture plots and labels; interactive zoom and hover remain features of the app.
## Verification
Install `requirements-dev.txt` as above, then run:

```bash
uv pip check --python .venv/bin/python
uv run --no-project --python .venv/bin/python python -m pytest -q
```

Tests cover lecture values, the stability crossing, compensator normalisations, aliasing identities, numerical instability, physical PID and state-space models, and Streamlit interactions across activities. Export tests check model recomputation, snapshot controls, fixed plotting limits, decoded GIF frames and playback duration. `requirements.txt` retains the project's minimum-version installation policy; `requirements-dev.txt` adds the test runner.
