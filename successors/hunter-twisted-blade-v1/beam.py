"""Hermite finite elements for the archived two-direction rotating beam."""

from functools import cache
from math import cos, pi, sin, sqrt

# Five-point Gauss rule on the unit interval.
GAUSS = (
    (0.046910077030668, 0.118463442528095),
    (0.230765344947158, 0.239314335249683),
    (0.5, 0.284444444444444),
    (0.769234655052842, 0.239314335249683),
    (0.953089922969332, 0.118463442528095),
)
BAND = 7


def shape(t, length):
    a = (1-3*t*t+2*t**3, length*(t-2*t*t+t**3), 3*t*t-2*t**3, length*(-t*t+t**3))
    b = ((6*t*t-6*t)/length, 1-4*t+3*t*t, (6*t-6*t*t)/length, -2*t+3*t*t)
    c = ((12*t-6)/length**2, (6*t-4)/length, (6-12*t)/length**2, (6*t-2)/length)
    return a, b, c


def mass_radius_integral(left_mass, right_mass, left_radius, length, t):
    dm = right_mass-left_mass
    return length*(left_mass*left_radius*t + (left_mass*length+dm*left_radius)*t*t/2 + dm*length*t**3/3)


@cache
def assemble(sections, root, spacing, pitch, subdivisions):
    n = (len(sections)-1)*subdivisions
    length = spacing/subdivisions
    m, b, g = ([[0.]*(BAND+1) for _ in range(4*n)] for _ in range(3))
    outer = [0.]*len(sections)
    for i in reversed(range(len(sections)-1)):
        outer[i] = outer[i+1]+mass_radius_integral(sections[i][0], sections[i+1][0], root+i*spacing, spacing, 1.)
    for e in range(n):
        j, sub = divmod(e, subdivisions)
        p, q = sections[j:j+2]
        for z, weight in GAUSS:
            t = (sub+z)/subdivisions
            mu, weak, strong, twist = [a+t*(b-a) for a,b in zip(p,q)]
            angle = (pitch+twist)*pi/180
            c, s = cos(angle), sin(angle)
            stiffness = ((strong*c*c+weak*s*s, (strong-weak)*c*s),
                         ((strong-weak)*c*s, strong*s*s+weak*c*c))
            axial = outer[j]-mass_radius_integral(p[0], q[0], root+j*spacing, spacing, t)
            v, d, dd = shape(z, length)
            weight *= length
            for i in range(8):
                row = 4*e+i-4
                if row < 0:
                    continue
                ia, ib = (i//4)*2+i%2, (i%4)//2
                for k in range(i+1):
                    if 4*e+k < 4:
                        continue
                    ka, kb = (k//4)*2+k%2, (k%4)//2
                    band = i-k
                    b[row][band] += weight*dd[ia]*dd[ka]*stiffness[ib][kb]
                    if ib == kb:
                        m[row][band] += weight*v[ia]*v[ka]*mu
                        g[row][band] += weight*d[ia]*d[ka]*axial
    return b, g, m


def inertia(k, m, shift):
    """Negative pivots of K - shift M, in node-order half-band storage."""
    pivots = []
    lower = []
    negative = 0
    for i, row in enumerate(k):
        first = max(0, i-BAND)
        out = [0.]*(BAND+1)
        for j in range(first, i):
            term = row[i-j]-shift*m[i][i-j]
            for p in range(first, j):
                term -= out[i-p]*lower[j][j-p]*pivots[p]
            out[i-j] = term/pivots[j]
        pivot = row[0]-shift*m[i][0]
        for j in range(first, i):
            pivot -= out[i-j]**2*pivots[j]
        if pivot == 0:
            raise ArithmeticError("zero LDL pivot")
        pivots.append(pivot)
        lower.append(out)
        negative += pivot < 0
    return negative


def modes(matrix, rpm, rotating_frame):
    b, g, m = matrix
    spin2 = (rpm*pi/30)**2
    k = []
    for i, (br, gr, mr) in enumerate(zip(b,g,m)):
        tangential = rotating_frame and i%4 < 2
        k.append([a+spin2*(f-u if tangential else f) for a,f,u in zip(br,gr,mr)])
    if inertia(k,m,0.) != 0:
        raise ArithmeticError("nonpositive eigenvalue in the benchmark")
    hi = 1.
    while inertia(k,m,hi) < 2:
        hi *= 4
        if hi > 1e10:
            raise ArithmeticError("mode search exceeded the benchmark range")
    bands = []
    for rank in (1,2):
        lo, top = 0., hi
        for _ in range(42):
            mid = (lo+top)/2
            if inertia(k,m,mid) < rank:
                lo = mid
            else:
                top = mid
        bands.append(sqrt((lo+top)/2)/(2*pi))
    return bands
