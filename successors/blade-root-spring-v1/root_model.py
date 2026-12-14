"""Root-and-curvature trial generation and exact spring form bounds."""

from decimal import Context, Decimal, localcontext, ROUND_HALF_EVEN
from fractions import Fraction as Q

from lineage import beam


def matrices(polynomials, cells, multiply):
    degree = len(polynomials) - 1
    moments, tension = beam.power_moments(cells, 2*(degree+2))
    slopes = [[Q(1)], *(beam.primitive(p) for p in polynomials)]
    movement = [beam.primitive(p) for p in slopes]

    def family(fields, weights):
        def entry(a, b):
            poly = multiply(a, b)
            return beam.dot(poly, weights[:len(poly)])
        return [[entry(a, b) for b in fields] for a in fields]

    return family(movement, moments), family(slopes, tension)


def trial(p, spectral, polys, operators, alpha, k):
    mass, axial = operators
    n = len(mass)
    diagonal = [alpha, *(Q(1,2*i+1) for i in range(n-1))]
    with localcontext(Context(prec=p["trial_decimal_precision"],rounding=ROUND_HALF_EVEN)):
        b = [[spectral.dec(x) for x in row] for row in mass]
        a = [[spectral.dec(k*axial[i][j] + (diagonal[i] if i==j else 0))
              for j in range(n)] for i in range(n)]
        l = spectral.cholesky(a)
        vector = [Decimal(1)] + [Decimal(0)]*(n-1)
        for _ in range(p["trial_iterations"]):
            rhs = spectral.forward(l,[beam.dot(row,vector) for row in b])
            solution = rhs.copy()
            for i in range(n-1,-1,-1):
                solution[i] = (rhs[i]-sum(l[j][i]*solution[j] for j in range(i+1,n)))/l[i][i]
            pivot = max(map(abs,solution))
            vector = [v/pivot for v in solution]
        units = p["trial_rounding_units"]
        coefficients = [Q(int((u*units).to_integral_value()),units) for u in vector]
    g = [sum(coefficients[i+1]*polys[i][j] for i in range(j,n-1)) for j in range(n-1)]
    return coefficients[0], g


def forms(cells, theta, g, alpha, multiply):
    slopes = beam.primitive(g)
    slopes[0] = theta
    u = beam.primitive(slopes)
    shear = mass_tip = geo_tip = Q(0)
    p, b, z = alpha*theta**2, Q(0), Q(0)
    pieces = []
    for a, c, density, tension in reversed(cells):
        force = beam.scaled(u,density)
        shear_field = beam.antiderivative_above(force,c,shear)
        mass_field = beam.antiderivative_above(shear_field,c,mass_tip)
        geo_field = beam.antiderivative_above(multiply(tension,slopes),c,geo_tip)
        shear, mass_tip, geo_tip = (beam.value(w,a) for w in (shear_field,mass_field,geo_field))
        powers = [(c**j-a**j)/j for j in range(1,2*len(g)+8)]
        gg, gb, gz = (multiply(g, field) for field in (g,mass_field,geo_field))
        p += beam.dot(gg,powers[:len(gg)])
        b += beam.dot(gb,powers[:len(gb)])
        z += beam.dot(gz,powers[:len(gz)])
        pieces.append((mass_field,geo_field,powers))
    b += theta*mass_tip
    z += theta*geo_tip
    h0, h1 = p*mass_tip - b*alpha*theta, z*mass_tip - b*geo_tip
    q0, q1, q2 = h0*h0/alpha, 2*h0*h1/alpha, h1*h1/alpha
    for bf, cf, powers in pieces:
        h0 = beam.add(beam.scaled(bf,p),beam.scaled(g,-b))
        h1 = beam.add(beam.scaled(bf,z),beam.scaled(cf,-b))
        a,m,c = (multiply(first,last) for first,last in ((h0,h0),(h0,h1),(h1,h1)))
        q0 += beam.dot(a,powers[:len(a)])
        q1 += 2*beam.dot(m,powers[:len(m)])
        q2 += beam.dot(c,powers[:len(c)])
    if not (p>0 and b>0 and z>=0 and q0>=0 and q2>=0 and q1*q1<=4*q0*q2):
        raise ValueError("positive spring form and squared residual")
    return {"elastic":p,"mass":b,"geometric":z,"numerator":[q0,q1,q2]}


def ritz(row,k):
    return (row["elastic"]+k*row["geometric"])/row["mass"]


def defect(row,beta,k):
    p,b,z = (row[name] for name in ("elastic","mass","geometric"))
    denominator = b - beta*(p+k*z)
    if denominator <= 0:
        return None
    return beam.value(row["numerator"],k)/(b*b*denominator)


def pair_margin(slow,fast,beta,speeds):
    corrections = [defect(fast,beta,k) for k in speeds]
    if any(v is None for v in corrections):
        return None
    return min(ritz(fast,k)-ritz(slow,k)-d for k,d in zip(speeds,corrections,strict=True))
