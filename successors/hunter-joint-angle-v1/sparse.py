"""Sparse exact simplex, including alternate objectives on the optimal face."""

from fractions import Fraction as Q
from math import gcd, lcm


def primitive(row):
    divisor = gcd(*row.values())
    return {j: v // divisor for j, v in row.items()} if divisor > 1 else row


def eliminate(row, pivot, column):
    # Each row keeps a common integer scale so elimination needs no per-entry division.
    lead, factor = pivot[column], row[column]
    scaled = {j: lead * value for j, value in row.items()}
    for j, value in pivot.items():
        value = scaled.get(j, 0) - factor * value
        if value:
            scaled[j] = value
        else:
            scaled.pop(j, None)
    return primitive(scaled)


class Tableau:
    def __init__(self, inequalities, columns):
        self.columns = columns
        self.rhs = columns + len(inequalities)
        self.marker = self.rhs + 1
        self.rows = []
        self.basis = list(range(columns, self.rhs))
        for i, (_, terms, bound) in enumerate(inequalities):
            if bound < 0:
                raise ValueError("a nonnegative right side is needed for the slack basis")
            merged = {j: Q(v) for j, v in (terms | {columns + i: 1, self.rhs: bound}).items() if v}
            common = lcm(*(v.denominator for v in merged.values()))
            self.rows.append(primitive({j: v.numerator * (common // v.denominator) for j, v in merged.items()}))

    def objective(self, terms):
        row = {j: -v for j, v in terms.items()} | {self.marker: 1}
        for b, value in zip(self.basis, self.rows, strict=True):
            if b in row:
                row = eliminate(row, value, b)
        return row

    def optimize(self, objective, primary=None):
        stagnant = 0
        bland = False
        for _ in range(5000):
            candidates = (j for j, v in objective.items() if j < self.rhs and v < 0
                          and (primary is None or j not in primary))
            enter = min(candidates, default=None, key=(lambda j: j) if bland else (lambda j: (objective[j], j)))
            if enter is None:
                return
            choices = [(Q(row.get(self.rhs, 0), row[enter]), self.basis[i], i)
                       for i, row in enumerate(self.rows) if row.get(enter, 0) > 0]
            if not choices:
                raise ValueError("shape objective is unbounded")
            step, _, leave = min(choices)
            stagnant = 0 if step else stagnant + 1
            bland |= stagnant >= 30
            pivot = self.rows[leave]
            self.basis[leave] = enter
            for i, row in enumerate(self.rows):
                if i != leave and enter in row:
                    self.rows[i] = eliminate(row, pivot, enter)
            updated = eliminate(objective, pivot, enter)
            objective.clear()
            objective.update(updated)
        raise ValueError("exact pivot budget exhausted")

    def certificate(self, inequalities, objective, primary=None):
        # A nonnegative multiple of the primary row certifies the face extremum
        # with an ordinary feasible dual for the combined objective.
        scale = objective[self.marker]
        first_scale = primary[self.marker] if primary else 1
        penalty = max([Q(0)] + [Q(-objective.get(j, 0) * first_scale, v * scale)
                                for j, v in (primary or {}).items() if j < self.rhs])
        primal = [Q(0)] * self.columns
        for b, row in zip(self.basis, self.rows, strict=True):
            if b < self.columns:
                primal[b] = Q(row.get(self.rhs, 0), row[b])
        dual = {}
        for i, (name, _, _) in enumerate(inequalities, self.columns):
            multiplier = Q(objective.get(i, 0), scale) + penalty * Q((primary or {}).get(i, 0), first_scale)
            if multiplier:
                dual[name] = multiplier
        return {"primal": primal, "dual": dual, "primary_multiplier": penalty}
