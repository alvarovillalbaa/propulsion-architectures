"""Broken-curvature Ritz spaces and exact polynomial weak-residual bounds."""
from fractions import Fraction as F
from math import comb


def add(a, b):
    return [(a[i] if i < len(a) else F(0)) + (b[i] if i < len(b) else F(0)) for i in range(max(len(a), len(b)))]


def scale(a, c):
    return [v * c for v in a]


def mul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def integral(a, low, high):
    return sum(c * (high ** (i + 1) - low ** (i + 1)) / (i + 1) for i, c in enumerate(a))


def shift_power(a, power):
    return [F(comb(power, i)) * (-a) ** (power - i) for i in range(power + 1)]


def basis(mesh, p):
    out = []
    for active, c in enumerate(mesh):
        a, b, h = c['a'], c['b'], c['b'] - c['a']
        for k in range(p):
            cells = []
            for j in range(len(mesh)):
                if j < active:
                    cells.append(([F(0)], [F(0)], [F(0)]))
                elif j == active:
                    cells.append((scale(shift_power(a, k + 2), 1 / ((k + 1) * (k + 2) * h ** k)),
                        scale(shift_power(a, k + 1), 1 / ((k + 1) * h ** k)), scale(shift_power(a, k), 1 / h ** k)))
                else:
                    slope = h / (k + 1)
                    cells.append(([h * h / ((k + 1) * (k + 2)) - b * slope, slope], [slope], [F(0)]))
            out.append(cells)
    return out


def tensions(mesh):
    out, after = [], F(0)
    for c in reversed(mesh):
        a, b, mu, radius = c['a'], c['b'], c['mu'], c['radius']
        out.append([after + mu * (radius * b + b * b / 2), -mu * radius, -mu / 2])
        after += mu * (radius * (b - a) + (b * b - a * a) / 2)
    return list(reversed(out))


def forms(mesh, p):
    bs, ts = basis(mesh, p), tensions(mesh)
    n = len(bs)
    B, G, M = [[[F(0) for j in range(n)] for i in range(n)] for _ in range(3)]
    rhs = [F(0)] * n
    for ci, c in enumerate(mesh):
        a, b = c['a'], c['b']
        for i in range(n):
            rhs[i] += integral(mul(c['q'], bs[i][ci][0]), a, b)
            for j in range(i + 1):
                B[i][j] += c['B'] * integral(mul(bs[i][ci][2], bs[j][ci][2]), a, b)
                G[i][j] += integral(mul(ts[ci], mul(bs[i][ci][1], bs[j][ci][1])), a, b)
                M[i][j] += c['mu'] * integral(mul(bs[i][ci][0], bs[j][ci][0]), a, b)
    for mat in [B, G, M]:
        for i in range(n):
            for j in range(i):
                mat[j][i] = mat[i][j]
    return {'B': B, 'G': G, 'M': M, 'rhs': rhs, 'basis': bs, 'tensions': ts}


def solve(matrix, rhs):
    n = len(rhs)
    a, b = [list(row) for row in matrix], list(rhs)
    for k in range(n):
        if a[k][k] <= 0:
            raise ValueError('positive Galerkin pivot required')
        for i in range(k + 1, n):
            factor = a[i][k] / a[k][k]
            for j in range(k + 1, n):
                a[i][j] -= factor * a[k][j]
            b[i] -= factor * b[k]
    x = [F(0)] * n
    for i in reversed(range(n)):
        x[i] = (b[i] - sum(a[i][j] * x[j] for j in range(i + 1, n))) / a[i][i]
    assert all(sum(matrix[i][j] * x[j] for j in range(n)) == rhs[i] for i in range(n))
    return x


def tail(polys, mesh):
    result, after = [], F(0)
    for poly, c in reversed(list(zip(polys, mesh))):
        primitive = [F(0)] + [v / (i + 1) for i, v in enumerate(poly)]
        right = sum(v * c['b'] ** i for i, v in enumerate(primitive))
        result.append(add([after + right], scale(primitive, -1)))
        after += integral(poly, c['a'], c['b'])
    return list(reversed(result))


def residual(mesh, form, x, omega2, nu2):
    values = []
    for ci in range(len(mesh)):
        fields = []
        for derivative in range(3):
            poly = [F(0)]
            for coefficient, bs in zip(x, form['basis']):
                poly = add(poly, scale(bs[ci][derivative], coefficient))
            fields.append(poly)
        values.append(fields)
    f = [add(c['q'], scale(v[0], nu2 * c['mu'])) for c, v in zip(mesh, values)]
    zeroth = tail(f, mesh)
    first = tail([[F(0)] + v for v in f], mesh)
    tension = tail([mul(t, v[1]) for t, v in zip(form['tensions'], values)], mesh)
    total = F(0)
    for c, v, z, one, t in zip(mesh, values, zeroth, first, tension):
        rho = add(add(one, scale([F(0)] + z, -1)), add(scale(v[2], -c['B']), scale(t, -omega2)))
        total += integral(mul(rho, rho), c['a'], c['b']) / c['B']
    assert total >= 0
    return total


def state(mesh, form, omega2, nu2):
    n = len(form['rhs'])
    A = [[form['B'][i][j] + omega2 * form['G'][i][j] for j in range(n)] for i in range(n)]
    H = [[A[i][j] - nu2 * form['M'][i][j] for j in range(n)] for i in range(n)]
    x = solve(H, form['rhs'])
    norm2 = sum(x[i] * A[i][j] * x[j] for i in range(n) for j in range(n))
    return {'x': x, 'A': A, 'norm2': norm2, 'residual2': residual(mesh, form, x, omega2, nu2)}
