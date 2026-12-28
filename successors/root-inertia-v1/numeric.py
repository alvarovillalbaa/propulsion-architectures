"""Pinned owner arithmetic with explicit trigonometric argument reduction."""
from fractions import Fraction as Q
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().parents[1]/'spinning-torsion-v1/intervals.py'
spec = importlib.util.spec_from_file_location('_root_inertia_directed', path)
a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
I = a.I
PI = a.pi_bounds()


def trig(value, cosine=False):
    value = I(value); center = (Q(value.lo)+Q(value.hi))/2
    n = round(center/((Q(PI.lo)+Q(PI.hi))/2))
    reduced = value-n*PI
    if reduced.lo < -4 or reduced.hi > 4:
        raise ValueError('reduced trigonometric domain')
    result = a.trig_box(reduced, cosine)
    return -result if n % 2 else result


def root_residual(beta, kappa, mu, mode):
    b = I(beta)
    value = b*trig(b)+(mu*b.square()-kappa)*trig(b, True)
    return -value if mode % 2 else value


def root(kappa, mu, mode, protocol):
    if kappa <= 0 or mu < 0 or mode not in (0, 1, 2):
        raise ValueError('positive spring,nonnegative inertia,first three modes')
    pad = Q(protocol['pole_margin_exact'])
    lo = Q(0) if mode == 0 else (Q(mode)-Q(1, 2))*Q(PI.hi)+pad
    hi = (Q(mode)+Q(1, 2))*Q(PI.lo)-pad
    if root_residual(lo, kappa, mu, mode).hi >= 0 or root_residual(hi, kappa, mu, mode).lo <= 0:
        raise ValueError('mode branch endpoint signs')
    count = 0
    while hi-lo > Q(protocol['continuum_root_width_exact']):
        if count >= protocol['maximum_root_bisections']:
            raise ValueError('continuum root budget')
        mid = (lo+hi)/2; residual = root_residual(mid, kappa, mu, mode)
        if residual.hi < 0:
            lo = mid
        elif residual.lo > 0:
            hi = mid
        else:
            raise ValueError('continuum root sign unresolved')
        count += 1
    return {'mode_index': mode, 'beta_exact': [str(lo), str(hi)],
            'endpoint_residuals': [root_residual(lo, kappa, mu, mode).dump(), root_residual(hi, kappa, mu, mode).dump()]}


def signature(beta):
    b = I(beta)
    return b.square()+b*trig(b, True)/trig(b)


def signature_inverse(target, protocol):
    lo, hi = Q(0), Q(PI.lo)/2-Q(protocol['pole_margin_exact'])
    for _ in range(protocol['maximum_root_bisections']):
        if hi-lo <= Q(protocol['inverse_root_width_exact']):
            return lo, hi
        mid = (lo+hi)/2; value = signature(mid)-target
        if value.hi < 0:
            lo = mid
        elif value.lo > 0:
            hi = mid
        else:
            raise ValueError('massless inverse sign unresolved')
    raise ValueError('massless inverse budget')
