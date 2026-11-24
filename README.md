# ELEC223 Interactive Control Labs
Streamlit activities for graphical interpretation in the ELEC223 lectures. The examples follow the slide decks in `../elec223-control-systems-marp/`. Each activity begins with a prediction, offers controls for a specific relationship, and includes an interpretation that can be revealed after discussion. Plots support zooming, hovering and PNG export.
## Run the course application
With the supplied local environment:

```bash
cd /home/leo/Academic/Codex/EEE/elec223-control-labs
.venv/bin/streamlit run lecture_app.py
```

For a fresh installation:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/streamlit run lecture_app.py
```

Alternatively, create and activate the Conda environment in `environment.yml`. The application uses the same dependencies as the original apps.
## Activities and lecture alignment
| Activity | Lectures | Graphical relationship | Standalone application |
|---|---|---|---|
| Poles and time response | 5–7 | Compare fixed natural frequency, damping ratio or real part; link poles to step and impulse responses | `poles_app.py` |
| Root-locus construction | 8 | Follow lecture examples from start points through breakaway and imaginary-axis crossing; test candidate poles | `root_locus_app.py` |
| Bode construction | 14 | Add individual gain, pole, zero and integrator contributions; compare exact magnitude with asymptotes; probe a sinusoid | `bode_app.py` |
| Margins and compensation | 9, 14–16 | Set PI, lead or lag parameters, reset gain at crossover, then inspect all margins, characteristic roots and step response | `compensation_app.py` |
| Sampling and the z-plane | 10–13 | Compare integration rules with the exact pole map; demonstrate aliasing, held samples and hold phase loss | `sampling_app.py` |

Run any standalone application with `streamlit run filename.py`. The original root-locus and Bode entry points now open the corresponding lecture activities. The original numerical helper modules remain available.
## Classroom use
See [TEACHING.md](TEACHING.md) for prompts, worked settings and interpretation notes. The course application collects the activities in a sidebar; standalone entry points keep navigation out of the way during a single lecture.

All feedback examples use unity negative feedback and zero initial conditions. Frequency axes use rad s⁻¹ except for the aliasing experiment, where frequencies use Hz. Stability is checked using the complete characteristic polynomial. The numerical locus covers the finite gain interval shown in its control; asymptotes indicate its behaviour towards infinity. Responses with rapidly growing modes use a shorter plotted interval, labelled on the figure, to keep values finite.
## Verification
Install pytest in the active environment and run:

```bash
.venv/bin/python -m pip install pytest
.venv/bin/python -m pytest -q
```

Tests cover lecture values, the stability crossing, compensator normalisations, aliasing identities, numerical instability, and Streamlit interactions across activities. The environment used for verification is recorded in `requirements-tested.txt`; `requirements.txt` retains the project's minimum-version installation policy.
