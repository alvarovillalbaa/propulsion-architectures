"""Authored harmonic response: Decimal complex banded LDL transpose solve."""
from decimal import Context, Decimal as D, ROUND_HALF_EVEN, localcontext
from fractions import Fraction as F
from functools import lru_cache
import importlib.util
from math import comb, isqrt
from pathlib import Path

def context(): return Context(prec=80, rounding=ROUND_HALF_EVEN)
def token(x): return '0' if x == 0 else format(x, '.50E')

class Z:
    def __init__(self, r=0, i=0): self.r, self.i = D(r), D(i)
    def __add__(self, b):
        b = asz(b); return Z(self.r+b.r, self.i+b.i)
    __radd__ = __add__
    def __neg__(self): return Z(-self.r, -self.i)
    def __sub__(self, b): return self+-asz(b)
    def __rsub__(self, b): return asz(b)+-self
    def __mul__(self, b):
        b = asz(b); return Z(self.r*b.r-self.i*b.i, self.r*b.i+self.i*b.r)
    __rmul__ = __mul__
    def __truediv__(self, b):
        b = asz(b); q = b.r*b.r+b.i*b.i
        return Z((self.r*b.r+self.i*b.i)/q, (self.i*b.r-self.r*b.i)/q)
    def conj(self): return Z(self.r, -self.i)
    def norm2(self): return self.r*self.r+self.i*self.i
    def __abs__(self): return self.norm2().sqrt()
    def pair(self): return [token(self.r), token(self.i)]

def asz(x): return x if isinstance(x, Z) else Z(x)
def decoded(x): return Z(*x)
def dec(x): return D(x.numerator)/D(x.denominator)

@lru_cache(maxsize=None)
def parent(name):
    path = Path(__file__).resolve().parent.parent/'blade-modes-v1'/name
    spec = importlib.util.spec_from_file_location('forced_parent_'+name[:-3], path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def physical(card, rpm, harmonic, zeta, lambda0):
    old = parent('modal.py'); p = old.parameters(card, rpm)
    g, m = card['geometry'], card['material']
    L, c, t = (D(g[k]) for k in ('span_m', 'chord_m', 'thickness_m'))
    E, rho = D(m['youngs_modulus_Pa']), D(m['density_kg_m3'])
    EI = E*c*t**3/12; drive2 = harmonic**2*p['kappa']
    return dict(p, L=L, t=t, E=E, rho=rho, EI=EI,
                force_scale=L**2/EI, drive2=drive2,
                drive_omega=drive2.sqrt()*p['omega_scale'],
                gamma=2*D(zeta)*D(lambda0).sqrt()*drive2.sqrt(),
                alpha_per_s=2*D(zeta)*D(lambda0).sqrt()*p['omega_scale'])

def integral(a): return sum((v/D(k+1) for k, v in enumerate(a)), Z())
def derivative(a): return [a[k]*k for k in range(1, len(a))] or [Z()]
def evaluate(a, x):
    v = Z()
    for c in reversed(a): v = v*x+c
    return v
def product(a, b):
    out = [Z() for _ in range(len(a)+len(b)-1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b): out[i+j] = out[i+j]+x*y
    return out
def shapes(h): return [[1, 0, -3, 2], [0, h, -2*h, h], [0, 0, 3, -2], [0, 0, -h, h]]

@lru_cache(maxsize=16)
def matrices(eta, n):
    _, M, B, G = parent('modal.py').assemble(eta, D(1), n)
    return B, G, M

def load(n, shape):
    if shape not in ('uniform', 'triangular'): raise ValueError('unknown normalized spatial load')
    h = D(1)/n; H = shapes(h); out = [D(0)]*(2*n)
    for e in range(n):
        f = [D(1)] if shape == 'uniform' else [2*D(e)/n, 2*h]
        for j, a in enumerate(H):
            k = 2*e+j-2
            if k >= 0: out[k] += h*integral(product(a, f)).r
    return out

def band_solve(A, rhs):
    """Complex symmetric LDL^T: no conjugation in the factorization."""
    n = len(A); diag = []; lower = [{} for _ in A]
    def at(i, j): return A[max(i,j)].get(min(i,j), Z())
    for i in range(n):
        pivot = at(i,i)-sum((v*v*diag[k] for k,v in lower[i].items()), Z())
        if abs(pivot) <= D('1e-55')*max(D(1), abs(at(i,i))):
            raise ArithmeticError('ambiguous complex LDL pivot')
        diag.append(pivot)
        for j in range(i+1, min(n, i+4)):
            cross = sum((lower[j].get(k,Z())*lower[i].get(k,Z())*diag[k]
                         for k in range(max(0,j-3), i)), Z())
            lower[j][i] = (at(j,i)-cross)/pivot
    y = []
    for i in range(n): y.append(asz(rhs[i])-sum((v*y[j] for j,v in lower[i].items()), Z()))
    u = [Z() for _ in rhs]
    for i in reversed(range(n)):
        u[i] = y[i]/diag[i]-sum((lower[j].get(i,Z())*u[j] for j in range(i+1,min(n,i+4))), Z())
    return u

def fe_pieces(u, n):
    full = [Z(), Z(), *u]; h = D(1)/n; H = shapes(h)
    return [(D(e)/n, h, [sum((full[2*e+j]*H[j][k] for j in range(4)), Z()) for k in range(4)]) for e in range(n)]

def forms(B, G, M, u, at):
    def q(A): return sum((u[i].conj()*at(A,i,j)*u[j] for i in range(len(u)) for j in range(max(0,i-3),min(len(u),i+4))),Z()).r
    return q(B), q(G), q(M)

def summarize(p, u, ell, A, B, G, M, pieces, at, band=True):
    n = len(u)
    def mv(matrix, i):
        js = range(max(0,i-3),min(n,i+4)) if band else range(n)
        return sum((at(matrix,i,j)*u[j] for j in js), Z())
    rhs = [p['force_scale']*v for v in ell]
    residual = max(abs(mv(A,i)-rhs[i]) for i in range(n))/max(abs(v) for v in rhs)
    qs = [sum((u[i].conj()*mv(X,i) for i in range(n)),Z()).r for X in (B,G,M)]
    qb, qg, qm = qs; work = sum((u[i].conj()*rhs[i] for i in range(n)), Z())
    scale = p['EI']/p['L']
    dissipated = scale*p['drive_omega']*p['gamma']*qm/2
    # work.imag = Im(conj(u).f) = -f.Im(u), hence input power is +work.imag.
    power_in = scale*p['drive_omega']*work.i/2
    probes = []
    for k in range(9):
        s = D(k)/8; piece = next((v for v in pieces if v[0] <= s <= v[0]+v[1]), None)
        start,h,coef = piece; probes.append(evaluate(coef,(s-start)/h).pair())
    return {'probes_u':probes, 'tip_u':probes[-1], 'forms':dict(zip(('bending','geometric_unit','mass'),qs)),
            'scaled_weak_residual':residual,
            'average_energy_J':{'bending':scale*qb/4, 'geometric_increment':scale*p['kappa']*qg/4, 'kinetic':scale*p['drive2']*qm/4},
            'average_power_W':{'input':power_in,'dissipated':dissipated},
            'power_relative_gap':abs(power_in-dissipated)/max(D('1e-80'),abs(dissipated)),
            'real_dynamic_identity_relative_gap':abs(qb+p['kappa']*qg-p['drive2']*qm-work.r)/max(D('1e-80'),abs(qb),abs(p['kappa']*qg),abs(p['drive2']*qm),abs(work.r))}

def fe(card, rpm, harmonic, zeta, lambda0, shape, n):
    with localcontext(context()):
        p = physical(card,rpm,harmonic,zeta,lambda0); B,G,M = matrices(p['eta'],n); old=parent('modal.py')
        A = [{j:Z(v+p['kappa']*G[i].get(j,D(0))-p['drive2']*M[i].get(j,D(0)),p['gamma']*M[i].get(j,D(0))) for j,v in row.items()} for i,row in enumerate(B)]
        ell=load(n,shape); u=band_solve(A,[p['force_scale']*v for v in ell])
        # All readbacks, including field bounds, refer to this serialized vector.
        u=[decoded(v.pair()) for v in u]; pieces=fe_pieces(u,n)
        out=summarize(p,u,ell,A,B,G,M,pieces,lambda A,i,j:A[max(i,j)].get(min(i,j),Z()))
        if n==64: out['vector']=[v.pair() for v in u]
        return out,p,pieces

def sqrt_interval(q, digits=36):
    if q < 0: raise ValueError('negative squared modulus')
    scale=10**digits; m=isqrt(q.numerator*scale*scale//q.denominator)
    lo=F(m,scale); hi=lo if lo*lo==q else F(m+1,scale)
    assert lo*lo<=q<=hi*hi
    return lo,hi

def rational_field_bounds(pieces):
    """Exact rational Bernstein upper and sampled lower bounds of reported fields.

    Complex norm is convex on each real-coordinate Bernstein control hull.
    This bounds the serialized finite field, not continuum discretization error.
    """
    maxima_lo=[F(0)]*3; maxima_hi=[F(0)]*3
    for _,h,coef in pieces:
        a=[(F(token(v.r)),F(token(v.i))) for v in coef]; h=F(h)
        for rank in range(3):
            degree=len(a)-1
            controls=[tuple(sum((a[j][c]*F(comb(k,j),comb(degree,j)) for j in range(k+1)),F(0)) for c in (0,1)) for k in range(degree+1)]
            qmax=max(x*x+y*y for x,y in controls)
            maxima_hi[rank]=max(maxima_hi[rank],sqrt_interval(qmax)[1])
            for t in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
                x,y=(sum((v[c]*t**j for j,v in enumerate(a)),F(0)) for c in (0,1))
                maxima_lo[rank]=max(maxima_lo[rank],sqrt_interval(x*x+y*y)[0])
            a=[tuple(v[c]*j/h for c in (0,1)) for j,v in enumerate(a) if j] or [(F(0),F(0))]
    return [(dec(lo),dec(hi)) for lo,hi in zip(maxima_lo,maxima_hi)]

def regimes(card,p,pieces):
    bounds=rational_field_bounds(pieces); criteria=card['criteria']; rows=[]
    for force in (D(1),D(50)):
        lo=[force*bounds[0][0],force*bounds[1][0],force*p['t']/(2*p['L'])*bounds[2][0]]
        hi=[force*bounds[0][1],force*bounds[1][1],p['maximum_centrifugal_axial_strain']+force*p['t']/(2*p['L'])*bounds[2][1]]
        # Omitting nonnegative DC axial strain from the lower strain bound is conservative.
        limits=[D(criteria[k]) for k in ('max_deflection_span_fraction','max_slope_rad','max_normal_strain')]
        within=all(b<=c for b,c in zip(hi,limits)) and p['model_regime_admitted']
        outside=any(b>c for b,c in zip(lo,limits))
        rows.append({'force_N':force,'status':'WITHIN_AUTHORED_LINEAR_REGIME' if within else 'OUTSIDE_AUTHORED_LINEAR_REGIME' if outside else 'INDETERMINATE',
                     'bounds':dict(zip(('deflection_span_fraction','slope_rad','total_normal_strain'),[{'lower':a,'upper':b,'limit':c} for a,b,c in zip(lo,hi,limits)])),
                     'strain_lower_omits_nonnegative_axial_DC':True})
    return rows
