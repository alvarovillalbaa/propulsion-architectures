"""Enclose the fundamental matrix for a cubic stiffness ramp."""

from fractions import Fraction

from intervals import Bounds, ZERO, bound, identity, multiply


def difference(later, earlier):
    return [[b - a for b, a in zip(right, left)] for right, left in zip(later, earlier)]


def local_generator(start, change, origin, span, duration):
    """Coefficients of h A(u0 + step*x) in local time x in [0, 1]."""
    u, w = origin, span
    smooth = (
        u * u * (3 - 2 * u),
        6 * w * u * (1 - u),
        3 * w * w * (1 - 2 * u),
        -2 * w**3,
    )
    step_time = duration * span
    constant = [[step_time * (a + smooth[0] * d) for a, d in zip(row, delta)]
                for row, delta in zip(start, change)]
    return [constant, *([[step_time * value * d for d in row] for row in change]
                        for value in smooth[1:])]


def integral_norm(coefficients, radius):
    return sum(max(sum(map(abs, row)) for row in matrix) * radius**k / k
               for k, matrix in enumerate(coefficients, 1))


def local_transition(coefficients, order, radius):
    """Integrate X'=B(x)X with X(0)=I on a segment satisfying the norm cap."""
    size = len(coefficients[0])
    b = [[[bound(v) for v in row] for row in matrix] for matrix in coefficients]
    series = [identity(size)]
    for k in range(1, order + 1):
        terms = [multiply(matrix, series[k-j-1]) for j, matrix in enumerate(b[:k])]
        series.append([[sum(entries, ZERO).divide(k) for entries in zip(*rows)]
                       for rows in zip(*terms)])
    # On |z|=radius, the complex straight-path integral bound gives
    # ||X(z)|| <= exp(2) < 8. Sum the Cauchy coefficient tail at x=1.
    error = bound(Fraction(8, (radius-1)*radius**order)).high
    total = [[sum(entries, ZERO) for entries in zip(*rows)] for rows in zip(*series)]
    return [[Bounds(v.low-error, v.high+error) for v in row] for row in total]


def transition(start, end, duration, order, radius, cap):
    if duration == 0:
        return identity(len(start)), 0
    if duration < 0 or cap != 2 or radius <= 1:
        raise ValueError("Invalid validated-ramp parameters")
    change = difference(end, start)

    def advance(origin, span):
        generator = local_generator(start, change, origin, span, duration)
        if integral_norm(generator, radius) <= cap:
            return local_transition(generator, order, radius), 1
        half = span / 2
        left, n_left = advance(origin, half)
        right, n_right = advance(origin + half, half)
        return multiply(right, left), n_left + n_right

    return advance(Fraction(0), Fraction(1))
