# State space and hidden modes

[All tutorials](../README.md) · [Physical models and PID](pid.md)

## What this activity explains

Lectures 17–18 introduce state variables, internal modes, controllability and
observability. This activity connects those ideas to the nonzero initial
conditions in Lecture 4 and the poles and stability studied earlier in the
course. The examples assess internal stability through the complete state
model and relate its modes to the measured output.

The two experiments answer complementary questions. The mass–spring–damper
model gives states physical meanings: displacement and velocity. The hidden-mode
model separates actuator reachability from sensor observability. Independent
variation of the input and sensor couplings identifies the role of each.

## Equations and parameters

A continuous linear state-space model is

$$
\dot x=Ax+Bu,\qquad y=Cx+Du,\qquad x(0)=x_0.
$$

For this activity, $x$ contains two states, $u$ is a scalar input, and $y$
is a scalar measured output. Thus $A$ is 2×2, $B$ is 2×1, $C$ is 1×2,
and $D=0$. Eigenvalues of $A$ describe the complete internal modes. Internal
asymptotic stability requires both eigenvalues to have negative real parts.

With zero initial conditions the input-to-output transfer is

$$
G(s)=C(sI-A)^{-1}B+D.
$$

The transfer function describes the zero-initial-condition input response.
A mode can disappear from this description when it is unreachable from the
input or unobservable at the output. A specified nonzero initial state adds
a free-response contribution determined by $A$ and $x_0$.

### The lecture's hidden unstable mode

The example uses

$$
A=\begin{bmatrix}-1&0\\0&\lambda_2\end{bmatrix},\quad
B=\begin{bmatrix}1\\B_2\end{bmatrix},\quad
C=\begin{bmatrix}1&C_2\end{bmatrix},\quad D=0.
$$

At $\lambda_2=2,\ B_2=C_2=0$, the zero-state transfer is $G(s)=1/(s+1)$,
and the complete internal eigenvalue set is −1 and +2 s⁻¹.
With $u=0$ and $x_0=[1,1]^T$,

$$
x_1(t)=e^{-t},\qquad x_2(t)=e^{2t},\qquad y(t)=e^{-t}.
$$

The measured output decays while the unmeasured state grows. These abstract
states have arbitrary consistent units. The coefficients $B_2$ and $C_2$
connect the second mode to the actuator and measurement, respectively.

The two-state rank tests are

$$
\mathcal C=[B\ AB],\qquad
\mathcal O=\begin{bmatrix}C\\CA\end{bmatrix}.
$$

Each property requires rank two. For distinct eigenvalues, changing $B_2$ from
0 to 1 makes both modes controllable; changing $C_2$ from 0 to 1 makes both
modes observable. These are separate properties. At $\lambda_2=-1$, the
eigenvalues coincide and this single-input, single-output diagonal model still
has rank one even when both couplings are nonzero.

### Physical states

For the mass–spring–damper model, choose $x_1=q$ in m and $x_2=\dot q$ in
m/s. The input is force $u$ in N and the output is displacement:

$$
A=\begin{bmatrix}0&1\\-k/m&-b/m\end{bmatrix},\qquad
B=\begin{bmatrix}0\\1/m\end{bmatrix},\qquad C=[1\quad0].
$$

With $m=1,\ b=10,\ k=20$, both rank tests give two. Initial displacement and
velocity are independent of the subsequently applied force. Under a constant
1 N force the stable final displacement is $1/k=0.05$ m, irrespective of the
decaying initial-state transient.

## Engineering interpretation

Assessing a plant at equilibrium requires the full eigenvalue set and the
actuator and sensor couplings. Internal stability determines the free motion;
controllability and observability determine which modes can be influenced and
measured. Nonzero initial conditions can excite an unreachable mode, giving
these distinctions direct consequences for the response.

| Quantity | Values in the example | Purpose |
|---|---|---|
| Fixed eigenvalue $\lambda_1$ | −1 s⁻¹ | Stable, measured reference mode |
| Second eigenvalue $\lambda_2$ | +2 s⁻¹ in the still; −0.8→+0.8 s⁻¹ in the GIF | Examine hidden growth and a stability crossing |
| Couplings $B_2$, $C_2$ | Both zero | Hide the second mode from actuator and sensor |
| Input and initial state | $u=0$, $x_0=[1,1]^T$ | Expose free motion without input forcing |
| Physical response interval | 0–4 s | Compare both states and the measured output |
| Animation playback | 8 s, repeating | Compare separate models while $\lambda_2$ changes |

![Hidden unstable state grows while the measured output decays](../assets/state-space.png)

In the static figure, $\lambda_2=2$ gives $x_2(4)\approx2981$, while
$y(4)=x_1(4)\approx0.0183$. The output and hidden state need separate vertical
axes: a common 0–3000 scale would make the measured decay look artificially flat.
The eigenvalue plot includes both modes. Their stability follows from the
eigenvalues of the complete matrix $A$ and is independent of the sensor coupling.

![Second eigenvalue crosses the stability boundary while the output hides it](../assets/state-space.gif)

The repeating **8 s parameter loop** sweeps $\lambda_2$ from −0.8 to
+0.8 s⁻¹, with couplings, input and initial state fixed. Each frame evaluates a
separate constant-matrix model over 0–4 s of physical time. The second mode changes
from decay to a constant at zero and then growth; the output stays $e^{-t}$.
The largest hidden-state endpoint here is $e^{0.8\cdot4}\approx24.53$, so this
animation uses a different useful vertical range from the $\lambda_2=2$ still.

To distinguish observation from actuation, hold $\lambda_2=2$ and vary $C_2$
alone: the initial growing mode becomes visible in $y$ without changing the
eigenvalues. Vary $B_2$ separately to check reachability. With zero input,
the free responses depend on $A$ and $x_0$. Assessing the effect of $B_2$
requires the controllability rank test or a separate driven-input experiment.
The rank matrices and eigenvalues together describe actuator access,
sensor access, and internal stability.

For physical initial states, a mass released with nonzero velocity and zero
force provides an independent check: displacement and velocity must evolve
consistently with the same state equations. Reducing positive damping to zero
produces sustained free oscillation while preserving the specified initial state.

## Python: internal modes, rank and physical initial conditions

This complete example uses `python-control` for state-space models and rank
matrices, and SciPy's `lsim` for the same constant-input, nonzero-initial-state
responses used in the app. The assertions distinguish the growing internal
state from the stable measured response. Run it in the documented environment.

```python
import control as ct
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import lsim

A = np.diag([-1.0, 2.0])
B = np.array([[1.0], [0.0]])
C = np.array([[1.0, 0.0]])
D = np.zeros((1, 1))
hidden = ct.ss(A, B, C, D)
t = np.linspace(0.0, 4.0, 801)
_, y, x = lsim((A, B, C, D), U=np.zeros_like(t), T=t, X0=[1.0, 1.0])
np.testing.assert_allclose(y, np.exp(-t), rtol=1e-10)
np.testing.assert_allclose(x[:, 1], np.exp(2*t), rtol=1e-10)
print("Internal eigenvalues:", np.linalg.eigvals(A))
print("Reduced input/output transfer:", ct.minreal(ct.ss2tf(hidden), verbose=False))
print("At 4 s: measured y =", y[-1], "; hidden x2 =", x[-1, 1])
assert y[-1] < 0.02 and x[-1, 1] > 2900
for coupling in [0.0, 1.0]:
    B_test = np.array([[1.0], [coupling]])
    C_test = np.array([[1.0, coupling]])
    rc = np.linalg.matrix_rank(ct.ctrb(A, B_test))
    ro = np.linalg.matrix_rank(ct.obsv(A, C_test))
    print(f"B2=C2={coupling:g}: controllability rank={rc}, observability rank={ro}")
    assert rc == ro == (1 if coupling == 0.0 else 2)
A_repeated = -np.eye(2)
assert np.linalg.matrix_rank(ct.ctrb(A_repeated, [[1.0], [1.0]])) == 1

m, b, k = 1.0, 10.0, 20.0
Ap = np.array([[0.0, 1.0], [-k/m, -b/m]])
Bp = np.array([[0.0], [1.0/m]])
Cp = np.array([[1.0, 0.0]])
tp = np.linspace(0.0, 10.0, 2001)
_, qp, xp = lsim((Ap, Bp, Cp, D), U=np.ones_like(tp), T=tp, X0=[0.5, -0.2])
assert np.linalg.matrix_rank(ct.ctrb(Ap, Bp)) == 2
assert np.linalg.matrix_rank(ct.obsv(Ap, Cp)) == 2
np.testing.assert_allclose(xp[0], [0.5, -0.2])
assert np.isclose(qp[-1], 1.0/k, atol=1e-8)
print("Physical final displacement:", qp[-1], "m; expected", 1.0/k, "m")

fig, axes = plt.subplots(2, 2, figsize=(12, 7))
axes[0, 0].plot(t, y, label="Measured output y = x1")
axes[1, 0].plot(t, x[:, 1], label="Hidden state x2", color="tab:red")
axes[0, 1].plot(tp, qp, label="Displacement q")
axes[0, 1].axhline(1.0/k, linestyle="--", color="gray", label="1/k")
axes[1, 1].plot(tp, xp[:, 1], label="Velocity qdot", color="tab:green")
axes[0, 0].set(title="Unstable internal mode, stable measured output", ylabel="Output (arbitrary units)")
axes[1, 0].set(ylabel="State x2 (arbitrary units)")
axes[0, 1].set(title="Physical initial state plus a 1 N force", ylabel="Displacement (m)")
axes[1, 1].set(ylabel="Velocity (m/s)")
for ax in axes.flat:
    ax.set_xlabel("Time (s)")
    ax.grid(True, alpha=0.3)
    ax.legend()
fig.tight_layout()
plt.show()
```

At 4 s, $y\approx0.0183$ while $x_2\approx2980.96$. Setting the two
couplings to one gives full rank for these distinct eigenvalues. The positive
eigenvalue remains +2 s⁻¹: rank determines actuator and sensor access to that
mode, and its eigenvalue determines growth.

## MATLAB equivalent

This complete example requires **Control System Toolbox**. MATLAB execution
remains unverified in this Python cloud environment. `lsim` receives the
initial state explicitly and evaluates its contribution together with the input.

```matlab
clear; close all;
A = diag([-1 2]); B = [1; 0]; C = [1 0]; D = 0;
sys = ss(A, B, C, D);
t = linspace(0, 4, 801)';
[y, ~, x] = lsim(sys, zeros(size(t)), t, [1; 1]);
assert(max(abs(y - exp(-t))) < 1e-9);
assert(max(abs(x(:,2) - exp(2*t))) < 1e-6);
disp('Internal eigenvalues:'); disp(eig(A));
disp('Reduced input/output transfer:'); disp(minreal(tf(sys)));
fprintf('At 4 s: measured y = %.6f; hidden x2 = %.6f\n', y(end), x(end,2));
for coupling = [0 1]
    Bt = [1; coupling]; Ct = [1 coupling];
    rc = rank(ctrb(A, Bt)); ro = rank(obsv(A, Ct));
    fprintf('B2=C2=%g: controllability rank=%d, observability rank=%d\n', coupling, rc, ro);
    assert(rc == 1+coupling && ro == 1+coupling);
end
assert(rank(ctrb(-eye(2), [1;1])) == 1);
m = 1; b = 10; k = 20;
Ap = [0 1; -k/m -b/m]; Bp = [0; 1/m]; Cp = [1 0];
physical = ss(Ap, Bp, Cp, 0);
tp = linspace(0, 10, 2001)';
[qp, ~, xp] = lsim(physical, ones(size(tp)), tp, [0.5; -0.2]);
assert(rank(ctrb(Ap, Bp)) == 2 && rank(obsv(Ap, Cp)) == 2);
assert(abs(qp(end) - 1/k) < 1e-8);
fprintf('Physical final displacement: %.6f m; expected %.6f m\n', qp(end), 1/k);
figure;
subplot(2,2,1); plot(t, y); ylabel('Output (arbitrary units)');
title('Unstable internal mode, stable measured output');
subplot(2,2,3); plot(t, x(:,2)); ylabel('Hidden state x2 (arbitrary units)');
subplot(2,2,2); plot(tp, qp); hold on; yline(1/k, '--');
ylabel('Displacement (m)'); title('Physical initial state plus a 1 N force');
subplot(2,2,4); plot(tp, xp(:,2)); ylabel('Velocity (m/s)');
for panel = 1:4
    subplot(2,2,panel); xlabel('Time (s)'); grid on;
end
```
