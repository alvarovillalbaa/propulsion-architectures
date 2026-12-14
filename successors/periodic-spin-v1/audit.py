"""Independent monomial-coordinate, principal-minor period-map check."""

from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, permutations, product
import json

from study import HERE, bind, read, require


def decimal(value):
    number = Q(value)
    return D(number.numerator)/D(number.denominator)


def matmul(a,b):
    return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]


def tangent(n, eta, omega2, alpha):
    power = list(range(2,n+2))
    m = [[D(1)/(a+b+1) for b in power] for a in power]
    k = []
    for a in power:
        entries = []
        for b in power:
            degree = a+b
            bend = D(a*(a-1)*b*(b-1))/(degree-3)
            geom = a*b*(eta/(degree*(degree-1))+D(1)/((degree+1)*(degree-1)))
            entries.append((bend+omega2*geom)/16)
        k.append(entries)
    aug = [line+col for line,col in zip(m,k)]
    for i in range(n):
        pivot = aug[i][i]
        aug[i] = [x/pivot for x in aug[i]]
        for j in range(n):
            if i!=j:
                factor = aug[j][i]
                aug[j] = [a-factor*b for a,b in zip(aug[j],aug[i])]
    front = [[D(0)]*n+[D(16*(i==j)) for j in range(n)] for i in range(n)]
    tail = [[-x for x in row[n:]]+[-alpha*(i==j) for j in range(n)] for i,row in enumerate(aug)]
    return front+tail


def expm(mat, time):
    size = len(mat)
    a = [[v*time for v in row] for row in mat]
    k = 0
    while max(sum(map(abs,row)) for row in a) > D(1)/8:
        a = [[v/2 for v in row] for row in a]
        k += 1
    power = result = [[D(i==j) for j in range(size)] for i in range(size)]
    for i in range(1,56):
        power = [[v/i for v in row] for row in matmul(a,power)]
        result = [[u+v for u,v in zip(x,y)] for x,y in zip(result,power)]
    for _ in range(k):
        result = matmul(result,result)
    return result


@cache
def expansions(n):
    orders = list(permutations(range(n)))
    return [(o, (-1)**sum(a>b for i,a in enumerate(o) for b in o[i+1:])) for o in orders]


def det(matrix):
    total = D(0)
    for order,sign in expansions(len(matrix)):
        term = D(sign)
        for i,j in enumerate(order):
            term *= matrix[i][j]
        total += term
    return total


def coefficients(matrix):
    ids = range(len(matrix))
    return [D(1)]+[(-1)**i*sum(det([[matrix[a][b] for b in minor] for a in minor]) for minor in combinations(ids,i))
                    for i in range(1,len(matrix)+1)]


def polynomial(coeffs, x):
    return sum(a*x**i for i,a in enumerate(reversed(coeffs)))


def enclosure(x, band, unit):
    low,high = (D(v)/unit for v in band)
    pad = D("1e-70")
    require(low-pad<=x<=high+pad, "independent high-precision value matches saved enclosure")


def check(card, transition, expected_det, unit):
    coeffs = coefficients(transition)
    require(abs(coeffs[-1]-expected_det)<D("1e-70"), "Liouville determinant")
    require(len(coeffs)==len(card["characteristic_coefficients_dyadic"]),"same characteristic degree")
    for x, interval in zip(coeffs,card["characteristic_coefficients_dyadic"],strict=True):
        enclosure(x,interval,unit)
    for k,v in card["p_at_unit_endpoints_dyadic"].items():
        enclosure(polynomial(coeffs,D(k)),v,unit)
    if card["classification"]=="real_growth":
        require(bool(card["growing_multiplier_magnitude_bounds"]),"at least one real sign-changing witness")
        for sign,(a,b) in card["growing_multiplier_magnitude_bounds"].items():
            multiplier = D(sign)
            require(polynomial(coeffs,multiplier*decimal(a))<0 and decimal(a)>=1 and
                    (b is None or polynomial(coeffs,multiplier*decimal(b))>0),"independent real multiplier sign bracket")
    elif card["classification"]=="decay":
        saved = card["schur_margin_lower_dyadic"]
        require(len(saved)==len(coeffs)-1 and min(saved)>0,"all strict saved Schur margins")
        for m in saved:
            reflection = coeffs[-1]/coeffs[0]
            require(abs(reflection)<1 and coeffs[0]-abs(coeffs[-1])+D("1e-70") >= D(m)/unit,
                    "independent normalized reflection check")
            next_leading = coeffs[0]**2-coeffs[-1]**2
            coeffs = [x*(coeffs[0])-reflection*coeffs[0]*y for x,y in zip(coeffs[:-1],reversed(coeffs))]
            coeffs[0] = next_leading
    else:
        require(card["classification"]=="unresolved" and (not card["schur_margin_lower_dyadic"] or
                  card["schur_margin_lower_dyadic"][-1]<=0),"unresolved roles remain reported")


def main():
    plan = read(HERE/"protocol.json")
    card = bind(plan)
    study = read(HERE/"results/study.json")
    with localcontext() as ctx:
        ctx.prec = 96
        g = card["geometry"]
        rho, young = (D(card["material"][k]) for k in ("density_kg_m3","youngs_modulus_Pa"))
        span = D(g["span_m"])
        eta = D(g["root_radius_m"])/span
        base2 = (young/rho)*(D(g["thickness_m"])**2)/(12*span**4)
        require(abs(base2-decimal(study["reference_frequency_squared_s_minus_2"]))<D("1e-85"),"independent source units")
        pi = D(plan["pi_decimal"])
        unit = 2**plan["arithmetic"]["dyadic_bits"]

        @cache
        def phase(n,rpm,alpha,h):
            return expm(tangent(n,eta,(pi*rpm/30)**2/base2,decimal(alpha)),decimal(h))

        frozen_grid = {(int(low),size,tl,th,a) for low,lo in plan["low_speed_and_dwells"].items()
                       for size,tl,th,a in product(plan["basis_dimensions"],lo,plan["high_speed_dwells"],plan["mass_damping_dimensionless"])}
        seen = set()
        tally = {}
        counts = Counter()
        for r in study["rows"]:
            low,high,n,tl,th,a = (r[x] for x in ("low_rpm","high_rpm","dimension","low_dwell","high_dwell","damping"))
            ident = (low,n,tl,th,a)
            require(ident in frozen_grid and ident not in seen and high==plan["high_speed_rpm"],"exact frozen switching roster")
            seen.add(ident)
            # Reversing the phase word preserves the eigenvalues by conjugacy.
            p = matmul(phase(n,low,a,tl),phase(n,high,a,th))
            check(r,p,(-n*decimal(a)*(decimal(tl)+decimal(th))).exp(),unit)
            group = tally.setdefault(str(low),{}).setdefault(str(n),{}).setdefault(a,Counter())
            group[r["classification"]] += 1
            counts[r["classification"]] += 1
        require(seen==frozen_grid and tally==study["summary"],"complete and independently aggregated matrix")
        control = plan["frozen_speed_controls"]
        a,h = control["damping_dimensionless"],control["dwell"]
        require({(r["dimension"],r["rpm"]) for r in study["controls"]}==set(product(plan["basis_dimensions"],control["speeds_rpm"])),"same fixed speed roster")
        for r in study["controls"]:
            n = r["dimension"]
            check(r,phase(n,r["rpm"],a,h),(-n*decimal(a)*decimal(h)).exp(),unit)
            require(r["classification"]=="decay","every positive-damped fixed speed control decays")
    print(json.dumps({"status":"PASS","independent_switching_spectra":len(seen),"fixed_speed_controls":len(study["controls"]),
                      "decimal_precision_digits":96,"switching_classifications":counts}))


if __name__ == "__main__":
    main()
