# Sampled feedback with a zero-order hold
[Tutorial home](../README.md) · [Sampling and the z-plane](sampling.md)
## Close the loop after discretising the plant
Open **Sampled feedback**. The plant is $\dot y=-2y+u$, with $y(0)=1$ and zero reference. Continuous feedback $u(t)=-Ky(t)$ gives a pole at $-(2+K)$. If the command is updated at sample instants, the plant evolves under a held input between updates. The solution over a hold interval is
$$
y(kT+\tau)=e^{-2\tau}y_k+\tfrac12(1-e^{-2\tau})u_k,\qquad 0\le\tau\le T.
$$
At $\tau=T$, write $y_{k+1}=ay_k+bu_k$, with $a=e^{-2T}$ and $b=(1-a)/2$. Substituting $u_k=-Ky_k$ gives the sampled closed-loop pole $z=a-bK$.
## Sweep through the boundary
At $T=\ln(2)/2$ s, $a=1/2$ and $b=1/4$. Predict the first two samples at each gain before moving the slider.

| Gain | Held-loop pole | First two samples after $y_0=1$ |
| ---: | ---: | --- |
| 2 | 0 | $0,0$ |
| 6 | −1 | $-1,1$ |
| 8 | −1.5 | $-1.5,2.25$ |

![Sampled gain sweep through z equal to minus one alongside continuous feedback](../assets/sampled-feedback.gif)
[End-state still](../assets/sampled-feedback.png)

The dots mark sample instants. Each interval follows the exact held-input plant. At $K=8$, reduce $T$ to $\ln(4/3)/2$ s and verify that $z=-0.25$. The sampled response then alternates and decays.
## Add one tick of computation delay
With a one-tick delay, the hold applies $u_k=-Ky_{k-1}$. The app starts with zero held command. The recurrence requires two samples and has characteristic equation $z^2-az+bK=0$. At $T=0.1$ s and $K=12$, the immediate loop has pole about $-0.269$. With delay, the two pole moduli are about 1.043 and the response grows.
## Python calculation
```python
import numpy as np

def held_response(gain, interval, ticks, delayed=False):
    a = np.exp(-2*interval)
    b = (1-a)/2
    samples = [1.]
    previous = 0.
    for _ in range(ticks):
        current = samples[-1]
        measurement = previous if delayed else current
        samples.append(a*current-b*gain*measurement)
        previous = current
    poles = np.roots([1, -a, b*gain]) if delayed else np.array([a-b*gain])
    return samples, poles

for gain, expected in ((2, 0), (6, -1), (8, -1.5)):
    samples, poles = held_response(gain, np.log(2)/2, 5)
    assert np.isclose(poles[0], expected)
    print(gain, poles, samples[:3])
_, immediate = held_response(12, .1, 5)
_, delayed = held_response(12, .1, 5, delayed=True)
assert max(abs(immediate)) < 1 < max(abs(delayed))
```
## MATLAB calculation
```matlab
T = log(2)/2;
a = exp(-2*T);
b = (1-a)/2;
for K = [2 6 8]
    z = a-b*K;
    disp([K, z, z.^(0:5)]);
end
T = .1;
a = exp(-2*T);
b = (1-a)/2;
K = 12;
immediate = a-b*K;
delayed = roots([1 -a b*K]);
assert(abs(immediate) < 1 && max(abs(delayed)) > 1);
```
