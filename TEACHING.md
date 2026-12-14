# Teaching with the graphical activities
The activities use the notation and worked examples in the supplied ELEC223 Marp decks. Ask students to commit to a sketch or prediction before moving a control. Reveal the interpretation after they have explained the observed change. During a demonstration, change one quantity while keeping the comparison curve visible.
## Lectures 1–4: PID control of a mass–spring–damper plant
Open **Physical models and PID**. The plant is `P(s)=1/(ms²+bs+k)`, with lecture values `m=1 kg`, `b=10 N s/m`, `k=20 N/m`. Select P, I, D, PI, PD, ID or PID and tune its active gains. Overlays use the lecture presets on the same plant and the same 1 m position-reference step; the selected controller uses your current sliders. The optional open-loop comparison is explicitly a different experiment: a 1 N force step.

Overlay P (`Kp=300`) and PD (`Kp=300, Kd=10`). Compare their displacement-amplitude traces, overshoot and settling times. Derivative action increases damping in this example. Then compare P with PI (`Kp=30, Ki=70`) or PID (`Kp=350, Ki=300, Kd=50`): the P response finishes at 0.9375 m, with a 0.0625 m error; the stable integral examples finish at 1 m. Evaluate each performance measure separately as the gains change. Excessive Ki can destabilise the loop.

The activity shows the selected response's measures in four readouts and compares every visible trace in a table:

- **Rise time:** the interval between the first 10% and 90% crossings of the total output change, measured from the initial displacement towards the theoretical final displacement. These step examples start from zero displacement.
- **Settling time:** the earliest time after which the output remains within the chosen band about its theoretical final displacement. The app uses a 2% half-width relative to the total output change and checks the remaining transient; 5% is another common criterion. The green band and dashed line mark the 2% band and final value; a vertical dotted line marks settling when confirmed.
- **Overshoot:** the peak excess above the theoretical final displacement, as a percentage of that value, observed within the plotted time window.
- **Steady-state error:** the signed difference `1 m − q(∞)` for the position-reference experiment. The open-loop force experiment reports displacement under its specified force input.

Timing measures use the calculated samples and a check of the remaining transient. Extend the calculation interval when a rise crossing or settling remains unconfirmed. Unstable or stability-boundary systems have no finite steady-state measures. A stable zero-final-output response, such as D-only control, has undefined normalised rise, settling and overshoot measures and a 1 m tracking error. In recording mode the selected controller's measures remain visible in the GIF as gains change; keep the controller family and overlays fixed between snapshots.

The published animations use 0–1 s views for P, PD and PID, 0–8 s for I, 0–10 s for D with a 1 s inset, and 0–12 s for PI and ID. These views resolve their selected transient features. Some slow tails continue beyond the displayed interval; numerical settling assessment can use a longer calculation. Each animation repeats over eight seconds with a one-second hold at each endpoint. The [range guide](docs/axis-ranges.md) records the physical views and their interpretation.
## Lectures 5–7: from poles to response shape
Start with ζ=0.4 and ωₙ=2 rad s⁻¹. Compare ζ=0.8 at the same natural frequency: the pole radius stays fixed while decay and oscillation change. Ask students to locate the peak and explain why the imaginary part determines its timing.

Switch to the same damping ratio and increase the comparison natural frequency. Students should identify a change in time scale with unchanged percentage overshoot. Under the same-real-part constraint, both pairs remain in the underdamped range, so their real parts coincide while oscillation frequency changes. For ζ=0 the envelope is constant.

Set ζ=0, 1 and 2 to connect undamped, critically damped and overdamped responses to their pole patterns. The 4/(ζωₙ) settling-time expression is presented as an approximation for the underdamped case. Extend the plotted time window before claiming that a response has settled. In the first-order experiment, cross a=0 to compare exponential decay, integration and exponential growth; the numerator remains 1, so stable DC gain changes with a.
## Lecture 8: construct before tracing
The six root-locus examples connect the geometric rules in Lecture 8 to numerical calculations. “Two poles: breakaway” provides the simple `1/[s(s+2)]` locus; “Three poles: stability crossing” uses `1/[s(s+1)(s+2)]`. These companion examples illustrate the lecture method. The supplied notes also use `1/(s³+5s²+8s+6)`, whose crossing occurs at K=34. State the plant before comparing numerical crossing gains.

For 1/[s(s+2)], ask for real-axis segments before increasing K from zero. At K=1 the poles meet at −1. For larger gain their real parts stay at −1. Compare the resulting step responses and distinguish faster oscillation from faster exponential decay.

For 1/[s(s+1)(s+2)], ask students to derive the Routh condition before setting K=6. The crossing pair is ±j√2; K>6 produces growing oscillations. The boundary label refers to characteristic roots. The simple imaginary pair produces sustained free oscillations; bounded resonant forcing can produce unbounded output. Strictly left-half-plane roots give decaying free modes and BIBO stability for this loop.

The candidate-pole tool separates the angle test from the gain calculation. Try −1+j for 1/[s(s+2)]: its angle satisfies the condition and K=2. Move the candidate off the vertical branch and explain why positive scalar gain preserves the phase mismatch. The numerical acceptance tolerance is 0.1°.
## Lecture 14: build the Bode curve
Begin with K=10 and a=1, leaving the zero and integrator off. This gives 10/(s+1), matching the final worked figure in lecture 14. At the corner, the exact magnitude is about 3 dB below the intersecting asymptotes. Use hover to compare the gain contribution, pole contribution and total.

Add a zero and predict the change in high-frequency slope. Reflect it into the right half-plane: the magnitude stays fixed while phase changes sign. Add the integrator to identify its −20 dB/decade and −90° contributions. The time-domain probe displays the sinusoidal particular solution. An integrator can retain an additional offset under zero initial conditions; include that component when calculating the complete response.
## Lectures 9 and 14–16: compensate and verify
Start with P(s)=1/(s+1), PI zero 0.2 rad s⁻¹ and intended crossover 2 rad s⁻¹. Automatic gain gives Kp≈2.225, Ki≈0.445 and phase margin ≈110.85°, reproducing lecture 15. Move the zero towards crossover and observe the phase loss while gain is recalculated to retain unity magnitude at the intended frequency. Inspect the actual step response before inferring transient performance from crossover alone.

For lead, use 30° at 4 rad s⁻¹. The activity gives zero −2.309, pole −6.928 and magnitude √3 at maximum phase, matching lecture 16. Ask why adding this network also requires a gain change. For lag, zero 0.2 and DC boost 10 give pole −0.02; compare the low-frequency improvement with the negative phase near crossover.

Switch to the three-pole plant and proportional control. Disable automatic gain and set K=6, then K=10. Relate the margin display to the root-locus crossing from lecture 8. Every finite positive-frequency crossover is listed. Check the characteristic roots independently when interpreting margins. Steady-state error is reported only for an asymptotically stable loop.

The uncompensated comparison retains the same scalar gain as the compensated loop. Lead is normalised to unity DC gain before K. Lag is normalised to unity high-frequency gain before K; its DC boost is z/p. These conventions match the worked lecture examples and must be considered when comparing controller magnitudes.
## Lectures 14–16: design with Bode margins
Open **Bode margin design** and start at 0° maximum lead. Ask students to locate both margins on the uncompensated loop. Increase the lead to 40° with fixed DC gain, then repeat with fixed crossover. Compare the two changes in phase margin with the phase added by the controller. The fixed-crossover case meets the design targets of 50° phase margin and 6 dB gain margin, while the step error increases because the gain is reduced.

Switch to lag at fixed crossover and increase the DC gain boost from 1 to 4. Read the step error and both margins, then lower the zero and compare the phase at crossover. The [Bode margin design tutorial](docs/tutorials/margin-design.md) includes the three sweeps and the calculations behind the readouts.
## Lead, lag and PID on a common physical plant
Open **Lead, lag and PID** to compare the same 1 m position-reference step on the mass–spring–damper plant. The selected lead or lag controller appears alongside a proportional baseline and an editable PI or filtered PID comparison. The table states the gains, complete characteristic roots and performance measures for each curve. These controllers share the plant and input; their gain normalisations are stated separately so that differences in response can be interpreted.

Begin with lead gain K=300, maximum phase 30° and centre 10 rad/s. Its corners are z≈5.774 and p≈17.321 rad/s. The decomposition into a proportional path and a filtered derivative gives Kp=300, Kd≈34.641 and Tf≈0.057735 s. Lead and the P baseline have the same DC gain and finish at 0.9375 m. Vary phase or centre separately and relate the response to the controller Bode plot.

For lag, retain K=300 and choose zero 0.2 rad/s with DC boost 10. The pole corner is p=0.02 rad/s, placing the pole at s=−0.02 s⁻¹. The final displacement is 150/151 m. Its extra state integrates with leakage, giving a finite DC gain. Compare the slow tail with ideal integral action in PI: stable PI removes constant-reference error in this model. The filtered PID comparison includes its derivative-filter pole in the stability check. A shorter response window may show the early transient while leaving a slow tail unresolved.

Both published studies include the P baseline and filtered PID comparison. The lead study uses a 0–1 s response view. The lag study uses K=30, zero 0.2 rad/s and DC boost 2→20 over 0–30 s, alongside a P baseline with Kp=30 and the same PID preset as the lead study. Its slow tail remains visible. Playback lasts eight seconds in both cases.
## Lectures 10–13: sampling and numerical stability
Map the stable pole s=−1 with T=0.5, 2 and 3 s. Exact sampling remains inside the unit circle. Forward Euler reaches z=−1 at T=2 and gives z=−2 at T=3, producing alternating numerical growth. The plotted sequences are free responses from x₀=1, allowing the magnitude and sign of each discrete pole to be interpreted directly.

In the aliasing experiment, retain the lecture settings f=70 Hz and fs=100 Hz. The 30 Hz cosine passes through every sample. The hold trace shows the values maintained between sample instants. Compare this staircase with both continuous cosines to identify the information lost through sampling.

At crossover 20 rad s⁻¹ and fs=100 Hz, hold phase loss is about 5.73°. Increasing the sample rate towards 115 Hz brings this below 5°, consistent with T≤0.00873 s in lecture 13. Compare this phase budget with the separate reconstruction condition fs>2f: a 70 Hz signal requires more than 140 samples/s.
## A visual transition from analogue to digital
Open **Analogue to digital** to compare two continuous signals and the reference hold on a common plot. Keep the blue reference at 70 Hz, sampling at 100 samples/s, and both phases at π/2. The red candidate at 30 Hz gives the same samples; 130 Hz gives a higher-frequency alias. The shared phase makes these sine waves equivalent to cosines.

Use **Prepare frequency sweep** to vary candidate frequency from 20 to 140 Hz while the reference, its filled sample dots and its hold remain fixed. The fifteen-second animation pauses at 30, 70 and 130 Hz. Open candidate dots and vertical differences show agreement or disagreement at every sampling instant. Matching at 70 Hz reproduces the reference itself; the other two matches are distinct aliases. Change the candidate phase separately to investigate the sine phase condition. Crossings of a continuous curve with a hold between sampling instants have no role in this comparison.

Ask students which analogue frequencies could explain an observed sample sequence. Then specify a useful signal band and an analogue anti-alias filter before choosing the sampling rate. The [tutorial](docs/tutorials/aliasing.md) gives the equivalent signal equations and short numerical calculations.
