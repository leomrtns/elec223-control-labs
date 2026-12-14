# Observer and state feedback
[Tutorial home](../README.md) · [State space and hidden modes](state-space.md)
## Lecture 18 self-check
Open **Observer and state feedback**. The model is $\ddot q+3\dot q+2q=u$, with position measured. Write $x=[q,\dot q]^T$ and
$$
A=\begin{bmatrix}0&1\\-2&-3\end{bmatrix},\quad
B=\begin{bmatrix}0\\1\end{bmatrix},\quad C=\begin{bmatrix}1&0\end{bmatrix}.
$$
The controllability matrix $[B,AB]$ and observability matrix $[C;CA]$ both have rank two. Assign the state-feedback poles of $A-BK$ to $-4,-5$ and observer poles of $A-LC$ to $-6,-7$. Matching characteristic polynomials gives $K=[18,6]$ and $L=[10,10]^T$.
## Feed back the estimated velocity
The observer evolves according to $\dot{\hat x}=A\hat x+Bu+L(y-C\hat x)$, with $u=-K\hat x$ for regulation to zero. Let $e=x-\hat x$. Then
$$
\begin{bmatrix}\dot x\\\dot e\end{bmatrix}
=\begin{bmatrix}A-BK&BK\\0&A-LC\end{bmatrix}\begin{bmatrix}x\\e\end{bmatrix}.
$$
The error evolves under $A-LC$, and its transient affects the plant through $BK$. The triangular form shows why the combined poles are the union of the controller and observer poles.

Start from position 1, velocity 0 and a zero estimate. Hold controller poles at $-4,-5$ and move observer poles from $-4,-5$ to $-6,-7$. Compare the velocity error throughout the interval. Faster observer poles shorten the late transient in this example, but the initial position mismatch can give a larger early velocity estimate excursion. Repeat with nonzero initial velocity.

![Fixed state-feedback poles and moving observer poles with the true and estimated velocity](../assets/observer.gif)
[End-state still](../assets/observer.png)
## Python calculation
```python
import numpy as np
from scipy.linalg import expm

a = np.array([[0., 1.], [-2., -3.]])
b = np.array([[0.], [1.]])
c = np.array([[1., 0.]])
k = np.array([[18., 6.]])
l = np.array([[10.], [10.]])
assert np.linalg.matrix_rank(np.hstack((b, a@b))) == 2
assert np.linalg.matrix_rank(np.vstack((c, c@a))) == 2
controller = a-b@k
observer = a-l@c
assert np.allclose(np.sort(np.linalg.eigvals(controller)), [-5, -4])
assert np.allclose(np.sort(np.linalg.eigvals(observer)), [-7, -6])
system = np.block([[controller, b@k], [np.zeros((2, 2)), observer]])
initial = np.array([1., 0., 1., 0.])  # x(0) followed by x(0) − x_hat(0).
for t in (0., .5, 1., 2.):
    q, velocity, pos_error, vel_error = expm(system*t) @ initial
    print(t, velocity, velocity-vel_error, vel_error)
```
## MATLAB calculation
```matlab
A = [0 1; -2 -3];
B = [0; 1];
C = [1 0];
K = [18 6];
L = [10; 10];
assert(rank([B A*B]) == 2 && rank([C; C*A]) == 2);
Ac = A-B*K;
Ao = A-L*C;
assert(norm(sort(eig(Ac))-[-5; -4]) < 1e-8);
assert(norm(sort(eig(Ao))-[-7; -6]) < 1e-8);
F = [Ac B*K; zeros(2) Ao];
initial = [1; 0; 1; 0];
for t = [0 .5 1 2]
    state = expm(F*t)*initial;
    disp([t, state(2), state(2)-state(4), state(4)]);
end
```
