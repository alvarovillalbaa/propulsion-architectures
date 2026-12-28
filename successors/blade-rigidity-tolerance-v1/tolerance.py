"""Compare the worst rigidity corners at a common steady speed."""

from fractions import Fraction as Q


def form_bound(row, alpha, x, beta):
    p, z, b = (row[k] for k in ("bending", "geometric", "mass"))
    q0, q1, q2 = row["residual_squared"]
    k = x / alpha
    form = p + k * z
    gap = b - beta * form
    ritz = alpha * form / b
    if gap <= 0:
        return None, ritz
    residual = q0 + k * (q1 + k * q2)
    return ritz - alpha * residual / (b * b * gap), ritz


def margin(first, second, scales, beta_second, band):
    """Lower bound on second minus first throughout a closed speed interval."""
    ends = []
    for x in band:
        _, upper = form_bound(first, scales[0], x, Q(0))
        lower, _ = form_bound(second, scales[1], x, beta_second)
        if lower is None:
            return None
        ends.append(lower - upper)
    return min(ends)


def refine_bracket(probe, ceiling):
    """Return proven endpoints, retaining unresolved grid points when needed."""
    if probe(0) != "ordered" or probe(ceiling) != "reversed":
        raise ValueError("registered starting bounds must be certified")
    lo, hi = 0, ceiling
    while hi - lo > 1:
        mid = (lo + hi) // 2
        state = probe(mid)
        if state == "ordered":
            lo = mid
        elif state == "reversed":
            hi = mid
        else:
            ordered, unresolved = lo, mid
            while unresolved - ordered > 1:
                step = (ordered + unresolved) // 2
                if probe(step) == "ordered":
                    ordered = step
                else:
                    unresolved = step
            unresolved, reversed_at = mid, hi
            while reversed_at - unresolved > 1:
                step = (unresolved + reversed_at) // 2
                if probe(step) == "reversed":
                    reversed_at = step
                else:
                    unresolved = step
            return ordered, reversed_at
    return lo, hi
