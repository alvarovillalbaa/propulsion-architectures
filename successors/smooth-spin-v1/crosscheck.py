"""Rebuild every smooth period using a second-order monomial-coordinate solver."""

from collections import Counter
from decimal import Decimal as D, localcontext
from functools import cache
from itertools import product
import json
import sys

from run import BEAM, HERE, PARENT, bind, digest, read, require


def cubic_samples(origin, step):
    values = [(origin + step*i/3)**2 * (3 - 2*(origin + step*i/3)) for i in range(4)]
    a, b, c, d = values
    first = b-a
    second = c-2*b+a
    third = d-3*c+3*b-a
    return [a, 3*first-3*second/2+third, 9*(second-third)/2, 9*third/2]


def displacement_ramp(start, end, duration, alpha, substeps, degree, matmul):
    """Independent q'' recurrence, with physical time recovered at each join."""
    n = len(start)
    eye = [[D(i == j) for j in range(2*n)] for i in range(2*n)]
    state = eye
    delta = [[y-x for x, y in zip(a,b)] for a,b in zip(start,end)]
    dt = duration/substeps
    for step in range(substeps):
        smooth = cubic_samples(D(step)/substeps, D(1)/substeps)
        stiffness = [[[dt**2 * (a*(j == 0) + s*d) for a,d in zip(row,change)]
                      for row,change in zip(start,delta)] for j,s in enumerate(smooth)]
        series = [state[:n], [[16*dt*v for v in row] for row in state[n:]]]
        for k in range(degree-1):
            terms = [matmul(mat, series[k-j]) for j,mat in enumerate(stiffness[:k+1])]
            next_coefficient = [
                [(sum(entries) - (alpha*dt*(k+1))*v) / ((k+2)*(k+1))
                 for entries,v in zip(zip(*rows), velocity)]
                for rows,velocity in zip(zip(*terms), series[k+1])
            ]
            series.append(next_coefficient)
        positions = [[sum(col) for col in zip(*rows)] for rows in zip(*series)]
        velocities = [[sum(i*v for i,v in enumerate(col))/(16*dt) for col in zip(*rows)]
                      for rows in zip(*series)]
        state = positions+velocities
    return state


def main():
    plan = read(HERE/"protocol.json")
    parent, old, blade = bind(plan)
    result = read(HERE/"results/study.json")
    require(digest(HERE/"freeze.json") == result["freeze_sha256"], "recorded smooth freeze")
    sys.path.insert(0, str(PARENT))
    from audit import check, decimal, expm, matmul, tangent
    from intervals import UNIT

    with localcontext() as ctx:
        ctx.prec = plan["audit_decimal_digits"]
        g = blade["geometry"]
        m = blade["material"]
        length = D(g["span_m"])
        eta = D(g["root_radius_m"])/length
        frequency2 = D(m["youngs_modulus_Pa"])*D(g["thickness_m"])**2/(D(12)*D(m["density_kg_m3"])*length**4)
        low, high = plan["rpm"]
        alpha = decimal(plan["damping"])

        @cache
        def generator(n, rpm):
            return tangent(n, eta, (D(parent["pi_decimal"])*rpm/30)**2/frequency2, alpha)

        @cache
        def plateau(n, rpm, time):
            return expm(generator(n, rpm), time)

        @cache
        def ramp(n, start, end, time):
            def inertia(rpm):
                return [[16*v for v in row[:n]] for row in generator(n,rpm)[n:]]

            options = [displacement_ramp(inertia(start), inertia(end), time, alpha, mesh, plan["audit_order"], matmul)
                       for mesh in plan["audit_substeps"]]
            require(max(abs(x-y) for a,b in zip(*options) for x,y in zip(a,b)) < D("1e-74"),
                    "independent ramp mesh parity")
            return options[-1]

        parent_labels = {(row["dimension"], row["low_dwell"], row["high_dwell"]): row["classification"]
                         for row in old["rows"] if (row["low_rpm"], row["high_rpm"], row["damping"]) ==
                         (low, high, plan["damping"])}
        controls = {(row["dimension"], row["low_dwell"], row["high_dwell"]): row["classification"]
                    for row in result["controls"]}
        require(controls == parent_labels and len(controls) == len(result["controls"]) == 27,
                "matched parent controls")
        roster = set(product(controls, plan["ramps"], plan["schedules"]))
        seen = set()
        counts = Counter()
        primary = Counter()
        basis_growth = Counter()
        for row in result["rows"]:
            dim, low_dwell, high_dwell = key = (row["dimension"], row["low_dwell"], row["high_dwell"])
            duration, design = row["ramp_dwell"], row["schedule"]
            role = (key, duration, design)
            require(role in roster and role not in seen and row["zero_ramp"] == controls[key], "smooth-spin paired roster")
            seen.add(role)
            time = decimal(duration)
            t0, t1 = map(decimal, row["plateaus"])
            source0, source1 = map(decimal, (low_dwell,high_dwell))
            offset = time if design == "hold_period" else D(0)
            require((t0,t1) == (source0-offset,source1-offset), "independent phase durations")
            period = t0+t1+2*time
            require(period == decimal(row["period"]), "period duration")
            # Start at the rising ramp, a cyclic permutation of the primary phase word.
            mono = matmul(plateau(dim,low,t0), matmul(ramp(dim,high,low,time),
                           matmul(plateau(dim,high,t1),ramp(dim,low,high,time))))
            check(row, mono, (-dim*alpha*period).exp(), UNIT)
            label = row["classification"]
            counts[label] += 1
            if design == "hold_period" and duration == "1/16":
                if dim == 3:
                    primary[label] += 1
                    if label == controls[key] == "real_growth":
                        primary["retained"] += 1
                if label == "real_growth":
                    basis_growth[(low_dwell,high_dwell)] += 1
        require(seen == roster and len(seen) == 216, "complete ramped roster")
        saved = result["primary"]
        require(saved["three_term_parent_growth_retained"] == primary.pop("retained",0) and
                saved["three_term_counts"] == primary and
                saved["all_three_basis_dimensions_grow"] == sum(v == 3 for v in basis_growth.values()),
                "recomputed primary endpoint")
    print(json.dumps({"status":"PASS", "ramped_roles":len(seen), "controls":len(controls),
                      "classifications":counts, "decimal_digits":ctx.prec,
                      "mesh_pair":plan["audit_substeps"]}))


if __name__ == "__main__":
    main()
