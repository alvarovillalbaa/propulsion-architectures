"""Independent consistent-mass spring/rod FE model with rational inertia checks."""
from fractions import Fraction as F
import math


def inertia(kappa, elements, eigenvalue, exact=False):
    if type(elements) is not int or elements < 1 or kappa <= 0:
        raise ValueError('positive spring and finite-element count required')
    n = F(elements) if exact else float(elements)
    lam = F(eigenvalue) if exact else float(eigenvalue)
    k = F(kappa) if exact else float(kappa)
    off = -n - lam / (6 * n)
    previous = None; count = 0
    for j in range(elements + 1):
        diagonal = (n - lam / (3 * n)) if j in (0, elements) else (2 * n - 2 * lam / (3 * n))
        if j == 0:
            diagonal += k
        pivot = diagonal if previous is None else diagonal - off * off / previous
        if pivot == 0:
            if exact:
                raise ValueError('exact principal pivot zero; no silent perturbation')
            pivot = -1e-250
        count += int(pivot < 0); previous = pivot
    return count


def first(kappa, elements, radius=F('1e-9')):
    lo, hi = 0., 3.
    for _ in range(70):
        mid = (lo + hi) / 2
        if inertia(kappa, elements, mid) == 0:
            lo = mid
        else:
            hi = mid
    proposal = F(str((lo + hi) / 2))
    lower, upper = proposal - radius, proposal + radius
    counts = [inertia(kappa, elements, x, exact=True) for x in [lower, upper]]
    if lower <= 0 or counts != [0, 1]:
        raise ValueError('first finite-element eigenvalue bracket not certified')
    return {'elements': elements, 'lambda_exact': [str(lower), str(upper)],
            'exact_inertia_counts': counts, 'float_proposal': float(proposal)}


def static_compliance(kappa, elements):
    n = F(elements); k = F(kappa)
    if elements < 1 or k <= 0:
        raise ValueError('positive static rod/spring domain required')
    diagonal = [n + k] + [2 * n] * (elements - 1) + [n]
    rhs = [F(0)] * elements + [F(1)]
    for j in range(1, elements + 1):
        factor = -n / diagonal[j - 1]
        diagonal[j] -= factor * -n
        rhs[j] -= factor * rhs[j - 1]
    solution = [F(0)] * (elements + 1)
    solution[-1] = rhs[-1] / diagonal[-1]
    for j in range(elements - 1, -1, -1):
        solution[j] = (rhs[j] + n * solution[j + 1]) / diagonal[j]
    return solution[-1]


def invert_signature(value):
    if not 1 < value < math.pi ** 2 / 4:
        raise ValueError('open finite-support signature range required')
    lo, hi = 1e-8, math.pi / 2
    for _ in range(100):
        z = (lo + hi) / 2
        if z * z + z / math.tan(z) < value:
            lo = z
        else:
            hi = z
    z = (lo + hi) / 2
    return z * math.tan(z)

