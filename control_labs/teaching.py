"""Numerical examples shared by the lecture activities (unity negative feedback)."""

from dataclasses import dataclass

import control as ct
import numpy as np


@dataclass(frozen=True)
class LocusExample:
    label: str
    numerator: tuple
    denominator: tuple
    formula: str
    maximum_gain: float
    initial_gain: float
    question: str
    explanation: str

    def system(self):
        return ct.tf(self.numerator, self.denominator)


LOCUS_EXAMPLES = [
    LocusExample("One pole and one zero", (1, 1), (1, 3), r"(s+1)/(s+3)", 30., 1.,
                 "Where does the pole finish as K increases?",
                 "The pole is −(3+K)/(1+K): it moves from −3 towards −1."),
    LocusExample("Two poles: breakaway", (1,), (1, 2, 0), r"1/[s(s+2)]", 20., 1.,
                 "At what gain do the two real poles meet? What stays fixed afterwards?",
                 "At K=1 the poles meet at −1. For K>1 they are −1 ± j√(K−1). "
                 "Their real parts remain fixed while oscillation frequency increases."),
    LocusExample("Three poles: asymptotes", (1,), (1, 6, 8, 0), r"1/[s(s+2)(s+4)]", 100., 8.,
                 "Which real-axis segments belong to the locus? Where do the asymptotes meet?",
                 "The real segments are (−∞,−4) and (−2,0). The centroid is −2; "
                 "the asymptote angles are 60°, 180° and 300°. Stability requires 0<K<48."),
    LocusExample("Three poles: stability crossing", (1,), (1, 3, 2, 0), r"1/[s(s+1)(s+2)]", 15., 3.,
                 "Predict the gain at which the conjugate pair crosses the imaginary axis.",
                 "The Routh first column is 1, 3, (6−K)/3, K. Stability requires 0<K<6. "
                 "At K=6 the poles are −3 and ±j√2."),
    LocusExample("Two poles and one zero", (1, 2), (1, 4, 3), r"(s+2)/[(s+1)(s+3)]", 30., 2.,
                 "Which branch approaches the finite zero and which tends to infinity?",
                 "The branch from −1 approaches −2; the branch from −3 tends to −∞. "
                 "The real segments are (−∞,−3) and (−2,−1)."),
    LocusExample("Conjugate poles and zeros", (1, 2, 2), (1, 6, 10),
                 r"[(s+1)^2+1]/[(s+3)^2+1]", 30., 1.,
                 "Predict the start and end points of both branches.",
                 "The branches start at −3 ± j and approach −1 ± j. "
                 "The characteristic polynomial is (1+K)s²+(6+2K)s+10+2K."),
]


def characteristic_roots(system, gain):
    """Keep characteristic roots even at K=0 or an exact pole–zero cancellation."""
    return np.roots(np.polyadd(system.den[0][0], gain * system.num[0][0]))


def stability_label(poles, tolerance=1e-7):
    if np.any(np.real(poles) > tolerance):
        return "Unstable"
    if np.any(np.abs(np.real(poles)) <= tolerance):
        # Repeated imaginary-axis roots have polynomially growing modes.
        axis = poles[np.abs(np.real(poles)) <= tolerance]
        if any(np.count_nonzero(np.abs(axis - pole) < 1e-5) > 1 for pole in axis):
            return "Unstable (repeated axis poles)"
        return "On stability boundary"
    return "Asymptotically stable"


def second_order(zeta, omega):
    return ct.tf([omega**2], [1, 2*zeta*omega, omega**2])


def controller(kind, zero=0.2, pole=0.02):
    if kind == "PI":
        return ct.tf([1, zero], [1, 0])
    if kind == "Lead":
        return ct.tf([1/zero, 1], [1/pole, 1])
    if kind == "Lag":
        return ct.tf([1, zero], [1, pole])
    return ct.tf([1], [1])


def crossover_gain(plant, compensator, omega):
    return float(1 / abs(ct.evalfr(plant * compensator, 1j*omega)))


def alias_frequency(frequency, sample_rate):
    """Cosine alias in [0, fs/2], in Hz."""
    return abs((frequency + sample_rate/2) % sample_rate - sample_rate/2)


def discrete_pole(pole, interval, method):
    if method == "Exact":
        return np.exp(pole * interval)
    if method == "Forward Euler":
        return 1 + pole * interval
    if method == "Backward Euler":
        return 1 / (1 - pole * interval)
    return (1 + pole * interval/2) / (1 - pole * interval/2)
