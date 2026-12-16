"""Bell–CHSH experiment. All outcomes are simulated, never hardware data.

Settings in (00, 01, 10, 11) order. Each row has outcomes (++,+−,−+,−−).
Alice uses Z and X. Bob uses axes at ±beta from Z in the XZ plane.
"""
from dataclasses import dataclass
from itertools import product

import numpy as np

from .core import BELL, I, X, Z, density

SIGNS = np.array([1, 1, 1, -1])
PRODUCTS = np.array([1, -1, -1, 1])
MODELS = ("bell", "mixture")


def prepare(model: str, visibility: float) -> np.ndarray:
    """Admix white noise with weight 1-v into Bell Φ+ or a classical mixture."""
    if model not in MODELS or not 0 <= visibility <= 1:
        raise ValueError("Choose bell/mixture and visibility in [0, 1].")
    rho = density(BELL["Φ+"]) if model == "bell" else np.diag([0.5, 0, 0, 0.5])
    return visibility * rho + (1 - visibility) * np.eye(4) / 4


def settings(beta_deg: float):
    if not np.isfinite(beta_deg):
        raise ValueError("A finite angle is required.")
    beta = np.deg2rad(beta_deg)
    z, x = np.cos(beta) * Z, np.sin(beta) * X
    return (Z, X), (z + x, z - x)


def joint_probabilities(model="bell", visibility=1.0, beta_deg=45.0):
    """Evaluate Tr[ρ (Πa ⊗ Πb)] for each setting and each outcome."""
    rho = prepare(model, visibility)
    alice, bob = settings(beta_deg)
    p = np.empty((4, 4))
    for row, (a, b) in enumerate(product(alice, bob)):
        for col, (x, y) in enumerate(product([1, -1], repeat=2)):
            projector = np.kron((I + x*a) / 2, (I + y*b) / 2)
            p[row, col] = np.trace(rho @ projector).real
    if p.min() < -1e-12 or not np.allclose(p.sum(axis=1), 1):
        raise ArithmeticError("Invalid joint probabilities.")
    p[p < 1e-14] = 0
    return p / p.sum(axis=1, keepdims=True)


def analytic(model, visibility, beta_deg):
    """Independent closed-form check. Accept a scalar or an angle grid."""
    if model not in MODELS or not 0 <= visibility <= 1:
        raise ValueError("Invalid state or visibility.")
    beta = np.deg2rad(beta_deg)
    return 2 * visibility * (np.cos(beta) + (np.sin(beta) if model == "bell" else 0))


def radius(shots: int, alpha=0.05) -> float:
    """Conservative two-sided Hoeffding half-width for one fixed design."""
    if shots <= 0 or not 0 < alpha < 1:
        raise ValueError("Use positive shots and alpha in (0,1).")
    return float(np.sqrt(8 * np.log(2 / alpha) / shots))


@dataclass(frozen=True)
class Run:
    probabilities: np.ndarray
    counts: np.ndarray
    shots: int

    @property
    def expected(self):
        return self.probabilities @ PRODUCTS

    @property
    def measured(self):
        return self.counts @ PRODUCTS / self.shots

    @property
    def s(self):
        return float(self.expected @ SIGNS)

    @property
    def estimates(self):
        return self.measured @ SIGNS


def simulate(model, visibility, beta_deg, shots, repeats, rng):
    """Draw four independent multinomials per trial, each of size shots."""
    if repeats <= 0 or shots <= 0 or not isinstance(shots, (int, np.integer)):
        raise ValueError("Positive integer sample sizes are required.")
    p = joint_probabilities(model, visibility, beta_deg)
    counts = np.stack([rng.multinomial(shots, row, size=repeats) for row in p], axis=1)
    return Run(p, counts, shots)


def local_strategies():
    """Enumerate every deterministic local assignment (A0,A1,B0,B1)."""
    for a0, a1, b0, b1 in product([-1, 1], repeat=4):
        yield a0, a1, b0, b1, a0*(b0+b1) + a1*(b0-b1)
