"""Separate rational quadrature,reverse elimination and direct residual audit."""
import argparse
from fractions import Fraction as F
from functools import lru_cache
import sys
import driver
import record


@lru_cache(maxsize=None)
def quadrature(n):
    nodes = [F(i, n - 1) for i in range(n)]
    weights = []
    for i, node in enumerate(nodes):
        coefficients, denominator = [F(1)], F(1)
        for j, other in enumerate(nodes):
            if i == j:
                continue
            out = [F(0)] * (len(coefficients) + 1)
            for k, value in enumerate(coefficients):
                out[k] -= other * value
                out[k + 1] += value
            coefficients = out
            denominator *= node - other
        weights.append(sum(value / (j + 1) for j, value in enumerate(coefficients)) / denominator)
    assert all(sum(w * x ** k for x, w in zip(nodes, weights)) == F(1, k + 1) for k in range(n))
    return tuple(zip(nodes, weights))


def shape(mesh, p, cell, x, derivative):
    values = []
    for active, c in enumerate(mesh):
        h, s = c['b'] - c['a'], x - c['a']
        for k in range(p):
            if cell < active:
                value = F(0)
            elif cell > active:
                value = F(0) if derivative == 2 else h / (k + 1) if derivative == 1 else h * h / ((k + 1) * (k + 2)) + (x - c['b']) * h / (k + 1)
            elif derivative == 2:
                value = (s / h) ** k
            elif derivative == 1:
                value = h * (s / h) ** (k + 1) / (k + 1)
            else:
                value = h * h * (s / h) ** (k + 2) / ((k + 1) * (k + 2))
            values.append(value)
    return values


def tension(mesh, cell, x):
    out = F(0)
    for j in range(cell, len(mesh)):
        c = mesh[j]
        a = x if j == cell else c['a']
        b, radius = c['b'], c['radius']
        out += c['mu'] * ((b * b - a * a) / 2 + radius * (b - a))
    return out


def load(c, x):
    return sum(v * x ** k for k, v in enumerate(c['q']))


def forms(mesh, p):
    n = len(mesh) * p
    matrices = [[[F(0) for j in range(n)] for i in range(n)] for _ in range(3)]
    B, G, M = matrices
    rhs = [F(0)] * n
    for ci, c in enumerate(mesh):
        h = c['b'] - c['a']
        for t, weight in quadrature(2 * p + 3):
            x, w = c['a'] + h * t, h * weight
            v, d, dd = [shape(mesh, p, ci, x, k) for k in range(3)]
            T, q = tension(mesh, ci, x), load(c, x)
            for i in range(n):
                rhs[i] += w * q * v[i]
                for j in range(i + 1):
                    B[i][j] += w * c['B'] * dd[i] * dd[j]
                    G[i][j] += w * T * d[i] * d[j]
                    M[i][j] += w * c['mu'] * v[i] * v[j]
    for matrix in matrices:
        for i in range(n):
            for j in range(i):
                matrix[j][i] = matrix[i][j]
    grid = []
    for ci, c in enumerate(mesh):
        h = c['b'] - c['a']
        for t, weight in quadrature(2 * p + 7):
            s, samples = c['a'] + h * t, []
            for j in range(ci, len(mesh)):
                segment = mesh[j]
                a, b = s if j == ci else segment['a'], segment['b']
                if a == b:
                    continue
                for node, w in quadrature(p + 3):
                    x = a + (b - a) * node
                    samples.append(((b - a) * w, x - s, load(segment, x), segment['mu'], tension(mesh, j, x),
                        shape(mesh, p, j, x, 0), shape(mesh, p, j, x, 1)))
            grid.append((h * weight / c['B'], c['B'], shape(mesh, p, ci, s, 2), samples))
    return {'B': B, 'G': G, 'M': M, 'rhs': rhs, 'residual_grid': grid}


def solve(matrix, rhs):
    # Reverse both axes and eliminate the rightmost physical coefficient first.
    n = len(rhs)
    a = [list(reversed(row)) + [value] for row, value in zip(reversed(matrix), reversed(rhs))]
    for k in range(n):
        pivot = a[k][k]
        if pivot <= 0:
            raise ValueError('positive reverse pivot required')
        for i in range(k + 1, n):
            multiplier = a[i][k] / pivot
            for j in range(k + 1, n + 1):
                a[i][j] -= multiplier * a[k][j]
    result = [F(0)] * n
    for k in range(n - 1, -1, -1):
        result[k] = (a[k][-1] - sum(a[k][j] * result[j] for j in range(k + 1, n))) / a[k][k]
    result.reverse()
    assert all(sum(row[j] * result[j] for j in range(n)) == v for row, v in zip(matrix, rhs))
    return result


def residual(form, coefficients, omega2, nu2):
    total = F(0)
    for outer_weight, B, second, samples in form['residual_grid']:
        value = -B * sum(c * v for c, v in zip(coefficients, second))
        for weight, lever, q, mu, T, phi, dphi in samples:
            deflection = sum(c * v for c, v in zip(coefficients, phi))
            slope = sum(c * v for c, v in zip(coefficients, dphi))
            value += weight * ((q + nu2 * mu * deflection) * lever - omega2 * T * slope)
        total += outer_weight * value * value
    assert total >= 0
    return total


def state(mesh, form, omega2, nu2):
    n = len(form['rhs'])
    A = [[form['B'][i][j] + omega2 * form['G'][i][j] for j in range(n)] for i in range(n)]
    shifted = [[A[i][j] - nu2 * form['M'][i][j] for j in range(n)] for i in range(n)]
    coefficients = solve(shifted, form['rhs'])
    norm2 = sum(coefficients[i] * A[i][j] * coefficients[j] for i in range(n) for j in range(n))
    return {'x': coefficients, 'A': A, 'norm2': norm2, 'residual2': residual(form, coefficients, omega2, nu2)}


@lru_cache(maxsize=1)
def expected(pin):
    return driver.build(sys.modules[__name__], record.checked(pin), pin)


def verify(report, pin):
    record.checked(pin)
    computed = expected(pin)
    if record.encoded(report) != record.encoded(computed):
        raise ValueError('independent complete report mismatch')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin,
        'study_sha256': record.sha(record.HERE / 'results/study.json'), 'counts': computed['counts'],
        'independent_kernels': 'closed basis evaluation,exact rational interpolatory quadrature,reverse elimination,nested weak-residual quadrature',
        'primary_model_or_study_imported': False, 'shared_cohort_enclosure_recipe_source_geometry_serialization_and_Fraction': True,
        'formal_proof_checker': False, 'physical_validation': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    path = record.HERE / 'results/audit.json'
    if a.mode == 'capture':
        record.write(record.HERE / 'results/first-audit-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
    if record.sha(record.HERE / 'results/study.json') != a.study_sha256:
        raise ValueError('external study identity')
    if a.mode == 'replay' and record.sha(path) != a.audit_sha256:
        raise ValueError('external audit identity')
    obj = verify(record.load(record.HERE / 'results/study.json'), a.freeze_sha256)
    if a.mode == 'capture':
        record.write(path, obj)
    elif path.read_bytes() != record.encoded(obj):
        raise ValueError('exact independent audit replay')
    print({'status': 'PASS', 'counts': obj['counts'], 'audit_sha256': record.sha(path)})
