# State space and hidden modes
[All tutorials](../README.md) · [Physical models and PID](pid.md)
## What this activity explains
Lectures 17–18 introduce state variables, internal modes, controllability and observability. This activity connects those ideas to the nonzero initial conditions in Lecture 4 and the poles and stability studied earlier in the course. Assess internal stability through the complete state model and compare its modes with the measured output.

For the physical experiment, choose displacement and velocity as states. In the hidden-mode experiment, vary the actuator and sensor couplings independently to examine controllability and observability.
## Equations and parameters
A continuous linear state-space model is
<!-- -->
$$
\dot x=Ax+Bu,\qquad y=Cx+Du,\qquad x(0)=x_0.
$$
<!-- -->
For this activity, $x$ contains two states, $u$ is a scalar input, and $y$ is a scalar measured output. Thus $A$ is 2×2, $B$ is 2×1, $C$ is 1×2, and $D=0$. Eigenvalues of $A$ describe the complete internal modes. Internal asymptotic stability requires both eigenvalues to have negative real parts.

With zero initial conditions the input-to-output transfer is
<!-- -->
$$
G(s)=C(sI-A)^{-1}B+D.
$$
<!-- -->
The transfer function describes the zero-initial-condition input response. A mode can disappear from this description when it is unreachable from the input or unobservable at the output. A specified nonzero initial state adds a free-response contribution determined by $A$ and $x_0$.
### The lecture's hidden unstable mode
The example uses
<!-- -->
$$
A=\begin{bmatrix}
-1&0\\
0&\lambda_2
\end{bmatrix},\quad
B=\begin{bmatrix}
1\\
B_2
\end{bmatrix},\quad
C=\begin{bmatrix}1&C_2\end{bmatrix},\quad D=0.
$$
<!-- -->
At $\lambda_2=2,\ B_2=C_2=0$, the zero-state transfer is $G(s)=1/(s+1)$, and the complete internal eigenvalue set is −1 and +2 s⁻¹. With $u=0$ and $x_0=[1,1]^T$,
<!-- -->
$$
x_1(t)=e^{-t},\qquad x_2(t)=e^{2t},\qquad y(t)=e^{-t}.
$$
<!-- -->
The measured output decays while the unmeasured state grows. These abstract states have arbitrary consistent units. The coefficients $B_2$ and $C_2$ connect the second mode to the actuator and measurement, respectively.

The two-state rank tests are
<!-- -->
$$
\mathcal C=[B\ AB],\qquad
\mathcal O=\begin{bmatrix}
C\\
CA
\end{bmatrix}.
$$
<!-- -->
Each property requires rank two. For distinct eigenvalues, changing $B_2$ from 0 to 1 makes both modes controllable; changing $C_2$ from 0 to 1 makes both modes observable. These are separate properties. At $\lambda_2=-1$, the eigenvalues coincide and this single-input, single-output diagonal model still has rank one even when both couplings are nonzero.
### Physical states
For the mass–spring–damper model, choose $x_1=q$ in m and $x_2=\dot q$ in m/s. The input is force $u$ in N and the output is displacement:
<!-- -->
$$
A=\begin{bmatrix}
0&1\\
-k/m&-b/m
\end{bmatrix},\qquad
B=\begin{bmatrix}
0\\
1/m
\end{bmatrix},\qquad C=[1\quad0].
$$
<!-- -->
With $m=1,\ b=10,\ k=20$, both rank tests give two. Initial displacement and velocity are independent of the subsequently applied force. Under a constant 1 N force the stable final displacement is $1/k=0.05$ m, irrespective of the decaying initial-state transient.
## Engineering interpretation
Assessing a plant at equilibrium requires the full eigenvalue set and the actuator and sensor couplings. Internal stability determines the free motion; controllability and observability determine which modes can be influenced and measured. Nonzero initial conditions can excite an unreachable mode, giving these distinctions direct consequences for the response.

| Quantity | Values in the example | Purpose |
|---|---|---|
| Fixed eigenvalue $\lambda_1$ | −1 s⁻¹ | Stable, measured reference mode |
| Second eigenvalue $\lambda_2$ | +2 s⁻¹ in the still; −0.8→+0.8 s⁻¹ in the GIF | Examine hidden growth and a stability crossing |
| Couplings $B_2$, $C_2$ | Both zero | Hide the second mode from actuator and sensor |
| Input and initial state | $u=0$, $x_0=[1,1]^T$ | Expose free motion without input forcing |
| Physical response interval | 0–4 s | Compare both states and the measured output |
| Animation playback | 8 s, repeating | Compare separate models while $\lambda_2$ changes |

![Hidden unstable state grows while the measured output decays](../assets/state-space.png)

In the static figure, $\lambda_2=2$ gives $x_2(4)\approx2981$, while $y(4)=x_1(4)\approx0.0183$. The output and hidden state need separate vertical axes: a common 0–3000 scale would make the measured decay look artificially flat. The eigenvalue plot includes both modes. Their stability follows from the eigenvalues of the complete matrix $A$ and is independent of the sensor coupling.

![Second eigenvalue crosses the stability boundary while the output hides it](../assets/state-space.gif)

The repeating **8 s parameter loop** sweeps $\lambda_2$ from −0.8 to +0.8 s⁻¹, with couplings, input and initial state fixed. Each frame evaluates a separate constant-matrix model over 0–4 s of physical time. The second mode changes from decay to a constant at zero and then growth; the output stays $e^{-t}$. The largest hidden-state endpoint here is $e^{0.8\cdot4}\approx24.53$, so this animation uses a different useful vertical range from the $\lambda_2=2$ still.

To distinguish observation from actuation, hold $\lambda_2=2$ and vary $C_2$ alone: the initial growing mode becomes visible in $y$ without changing the eigenvalues. Vary $B_2$ separately to check reachability. With zero input, the free responses depend on $A$ and $x_0$. Assessing the effect of $B_2$ requires the controllability rank test or a separate driven-input experiment. The rank matrices and eigenvalues together describe actuator access, sensor access, and internal stability.

For physical initial states, a mass released with nonzero velocity and zero force provides an independent check: displacement and velocity must evolve consistently with the same state equations. Reducing positive damping to zero produces sustained free oscillation while preserving the specified initial state.
## Python calculations
For the hidden-mode example, construct the full state matrices and supply the initial state explicitly. `lsim` returns the time vector, measured output and state history. Each row of the state history refers to one time point; its columns contain $x_1$ and $x_2$. Python indexing begins at zero, so `states[:, 1]` selects the complete second-state history.

```python
import control as ct
import numpy as np
from scipy.signal import lsim

A = np.diag([-1.0, 2.0])          # Mode rates in 1/s.
B = np.array([[1.0], [0.0]])      # A column: how input enters each state.
C = np.array([[1.0, 0.0]])        # A row: y measures only the first state.
D = np.zeros((1, 1))             # No direct input term in the output.
system = ct.ss(A, B, C, D)       # dx/dt=Ax+Bu; y=Cx+Du.
time = np.linspace(0.0, 4.0, 401) # Physical seconds.

# U is input at T; X0 supplies both initial states. Here U=0 gives free motion.
input_values = np.zeros_like(time)
tout, output, states = lsim((A, B, C, D), U=input_values, T=time, X0=[1.0, 1.0])
print("Internal modes (1/s):", ct.poles(system))
print("Output and second state at", time[-1], "s:", output[-1], states[-1, 1])
# Apply y=Cx+Du to each row; @ multiplies arrays and C.T transposes the output row.
expected_y = (states @ C.T).squeeze() + D[0, 0]*input_values
np.testing.assert_allclose(output, expected_y, rtol=1e-10, atol=1e-12)

# ctrb forms [B, AB]; obsv forms stacked rows [C; CA]. Rank counts independent directions.
reachable = np.linalg.matrix_rank(ct.ctrb(A, B))
observable = np.linalg.matrix_rank(ct.obsv(A, C))
print("Controllability and observability ranks:", reachable, observable)
# Rank two is needed for access to both independent state directions.

# Give the same state equations physical meanings: displacement and velocity.
m, b, k = 1.0, 10.0, 20.0       # kg, N s/m, N/m.
A_physical = np.array([[0.0, 1.0], [-k/m, -b/m]])
physical = ct.ss(A_physical, [[0.0], [1.0/m]], [[1.0, 0.0]], 0)
physical_poles = ct.poles(physical)
print("Mass–spring–damper modes (1/s):", physical_poles)
if np.all(physical_poles.real < -1e-9):
    print("Final displacement under 1 N (m):", ct.dcgain(physical))
    assert np.isclose(ct.dcgain(physical), 1.0/k)
```

The baseline controllability and observability ranks are both one. Why can the measured output decay while an internal state grows? Change the second entry of `C` to one and calculate the same initial-state response. Then consider changing the second entry of `B` with the input still zero. Which response should change, and which rank test should change? For the physical model, reduce `b` to zero and examine the eigenvalues. Explain how that change affects the free response from an initial displacement.
## MATLAB calculations
This equivalent script requires **Control System Toolbox** and remains unexecuted in MATLAB in this environment. MATLAB indexing begins at one: `x(:,2)` selects the second state, and `x(end,2)` selects its final calculated sample. In `lsim`, the arguments after the system give input values, time points and the initial state; the returned arrays contain output, time and states.

```matlab
clear;
A = diag([-1 2]);             % Mode rates in 1/s.
B = [1; 0];                  % Column: input coupling to each state.
C = [1 0]; D = 0;            % Row: measured-state combination; direct term zero.
system = ss(A, B, C, D);     % dx/dt=Ax+Bu; y=Cx+Du.
t = linspace(0, 4, 401)';    % Column of physical time points in seconds.

% Zero input and nonzero initial state give the free response.
inputValues = zeros(size(t));
[y, tout, x] = lsim(system, inputValues, t, [1; 1]);
disp('Internal modes (1/s):'); disp(pole(system));
fprintf('At %g s: y=%.6f; x2=%.6f\n', t(end), y(end), x(end,2));
% Each row stores a state vector; transpose C to apply y=Cx+Du to all rows.
expected_y = x*C.' + D*inputValues;
assert(max(abs(y-expected_y)) < 1e-9);

% Rank counts independent columns of [B AB] or rows of [C; CA].
reachable = rank(ctrb(A, B));
observable = rank(obsv(A, C));
fprintf('Controllability rank=%d; observability rank=%d\n', reachable, observable);
% Full access to this two-state system would require rank two.

% Physical states q and dq/dt use the mass, damping and spring parameters.
m = 1; b = 10; k = 20;       % kg, N s/m, N/m.
Ap = [0 1; -k/m -b/m];
physical = ss(Ap, [0; 1/m], [1 0], 0);
physical_poles = pole(physical);
disp('Mass–spring–damper modes (1/s):'); disp(physical_poles);
if all(real(physical_poles) < -1e-9)
    fprintf('Final displacement under 1 N: %.6f m\n', dcgain(physical));
    assert(abs(dcgain(physical)-1/k) < 1e-12);
end
```
