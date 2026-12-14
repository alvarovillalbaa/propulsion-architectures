"""Consistent-mass torsion FE with exact integer continuant mode counts."""
from fractions import Fraction as Q
import math


def matrices(kappa, mu, n):
    if kappa <= 0 or mu < 0 or type(n) is not int or n < 1:
        raise ValueError('positive spring,nonnegative inertia and positive mesh')
    kd = [Q(n)+kappa]+[Q(2*n)]*(n-1)+[Q(n)]
    md = [Q(1, 3*n)+mu]+[Q(2, 3*n)]*(n-1)+[Q(1, 3*n)]
    return kd, Q(-n), md, Q(1, 6*n)


def count(kappa, mu, n, value):
    kd, ko, md, mo = matrices(kappa, mu, n)
    scale = math.lcm(*(v.denominator for v in kd+md+[ko, mo]))
    diag = [int(scale*k)*value.denominator-int(scale*m)*value.numerator for k, m in zip(kd, md)]
    off = int(scale*ko)*value.denominator-int(scale*mo)*value.numerator
    if off == 0:
        raise ValueError('nonzero tridiagonal off-diagonal required')
    previous, current = 1, diag[0]; signs = [1]
    if current:
        signs.append(1 if current > 0 else -1)
    for a in diag[1:]:
        following = a*current-off*off*previous
        previous, current = current, following
        if current:
            signs.append(1 if current > 0 else -1)
    return sum(a != b for a, b in zip(signs, signs[1:]))


def float_count(kappa, mu, n, value):
    kd, ko, md, mo = matrices(kappa, mu, n); off = float(ko)-value*float(mo)
    previous = None; result = 0
    for k, m in zip(kd, md):
        pivot = float(k)-value*float(m)
        if previous is not None:
            pivot -= off*off/previous
        if pivot == 0:
            pivot = -1e-250
        result += pivot < 0; previous = pivot
    return result


def mode(kappa, mu, n, index, radius):
    lo, hi = 0., 128.
    if float_count(kappa, mu, n, lo) != 0 or float_count(kappa, mu, n, hi) <= index:
        raise ValueError('FE proposal bracket')
    for _ in range(65):
        mid = (lo+hi)/2
        if float_count(kappa, mu, n, mid) <= index:
            lo = mid
        else:
            hi = mid
    center = Q.from_float((lo+hi)/2); low, high = center-radius, center+radius
    counts = [count(kappa, mu, n, low), count(kappa, mu, n, high)]
    if low <= 0 or counts != [index, index+1]:
        raise ValueError('exact FE mode-index bracket refused')
    return {'elements': n, 'mode_index': index, 'lambda_exact': [str(low), str(high)], 'exact_inertia_counts': counts}


def static(kappa, n):
    diagonal = [Q(n)+kappa]+[Q(2*n)]*(n-1)+[Q(n)]; rhs = [Q(0)]*n+[Q(1)]
    for i in range(1, n+1):
        f = -Q(n)/diagonal[i-1]; diagonal[i] -= f*(-n); rhs[i] -= f*rhs[i-1]
    solution = [Q(0)]*(n+1); solution[-1] = rhs[-1]/diagonal[-1]
    for i in range(n-1, -1, -1):
        solution[i] = (rhs[i]+n*solution[i+1])/diagonal[i]
    return solution[-1]
