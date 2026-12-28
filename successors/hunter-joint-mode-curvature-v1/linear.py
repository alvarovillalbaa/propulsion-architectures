"""Small exact simplex with a feasible slack basis and Bland pivot order."""

from fractions import Fraction as Q


def maximize_first(inequalities, variables):
    """Maximize x[0] under A x <= b and x >= 0, with b >= 0."""
    count = len(inequalities)
    table = []
    for i, (_, coefficients, bound) in enumerate(inequalities):
        if bound < 0:
            raise ValueError("a nonnegative right side is needed for the slack basis")
        table.append([*map(Q, coefficients), *(Q(i == j) for j in range(count)), Q(bound)])
    objective = [Q(-1), *([Q(0)] * (variables+count))]
    table.append(objective)
    basis = list(range(variables, variables+count))
    for pivots in range(5000):
        enter = next((i for i, v in enumerate(objective[:-1]) if v < 0), None)
        if enter is None:
            solution = [Q(0)] * variables
            for i, variable in enumerate(basis):
                if variable < variables:
                    solution[variable] = table[i][-1]
            return solution, objective[variables:-1], pivots
        choices = [(row[-1]/row[enter], basis[i], i) for i, row in enumerate(table[:-1]) if row[enter] > 0]
        if not choices:
            raise ValueError("unbounded objective")
        _, _, leave = min(choices)
        old = table[leave]
        pivot = [entry/old[enter] for entry in old]
        table[leave] = pivot
        basis[leave] = enter
        for i, row in enumerate(table):
            if i != leave and row[enter]:
                factor = row[enter]
                row[:] = [a-factor*b for a, b in zip(row, pivot, strict=True)]
    raise ValueError("bounded exact pivot count exhausted")
