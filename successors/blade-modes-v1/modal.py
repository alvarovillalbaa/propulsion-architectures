"""Uniform straight rotating-beam flap modes, consistent-mass Hermite Ritz."""
from decimal import Context, Decimal as D, localcontext, ROUND_HALF_EVEN
import importlib.util
from pathlib import Path

PI=D('3.1415926535897932384626433832795028841971693993751')


def context():
    return Context(prec=80,rounding=ROUND_HALF_EVEN,Emin=-999999,Emax=999999)


def helpers():
    p=Path(__file__).resolve().parent.parent/'centrifugal-stiffening-v1/mechanics.py'
    spec=importlib.util.spec_from_file_location('ae03_frozen_static_polynomials',p)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def token(x):
    if not x.is_finite():raise ValueError('nonfinite output')
    return '0' if x==0 else format(x,'.50E')


def parameters(card,rpm):
    with localcontext(context()):
        if type(rpm) is not str or len(rpm)>100:raise ValueError('RPM decimal string required')
        speed=D(rpm)
        if not speed.is_finite() or not 0<=speed<=20000:raise ValueError('RPM outside computational domain')
        g,m=card['geometry'],card['material']
        if m['qualified_allowable_Pa'] is not None:raise ValueError('no qualified strength admitted')
        L,c,t,r0=(D(g[k]) for k in ('span_m','chord_m','thickness_m','root_radius_m'))
        E,rho=(D(m[k]) for k in ('youngs_modulus_Pa','density_kg_m3'))
        if not all(x.is_finite() and x>0 for x in (L,c,t,E,rho)) or not r0.is_finite() or r0<0:
            raise ValueError('positive finite geometry/material required')
        omega=speed*2*PI/60;mu=rho*c*t;EI=E*c*t**3/12
        eta=r0/L;kappa=mu*omega**2*L**4/EI
        axial_strain=rho*omega**2*L**2*(eta+D('.5'))/E
        admitted=L/t>=D(card['criteria']['min_slenderness']) and axial_strain<=D(card['criteria']['max_normal_strain'])
        return {'eta':eta,'kappa':kappa,'omega_scale':(EI/(mu*L**4)).sqrt(),
                'maximum_centrifugal_axial_strain':axial_strain,'model_regime_admitted':admitted}


def assemble(eta,kappa,elements):
    if type(elements) is not int or elements<2 or elements>128 or elements&(elements-1):
        raise ValueError('power-of-two elements2..128 required')
    if eta<0 or kappa<0:raise ValueError('nonnegative hub and spin parameter required')
    h=D(1)/elements;size=2*elements
    Kb,Kg,M=([{} for _ in range(size)] for _ in range(3));old=helpers()
    shape=[[D(1),D(0),D(-3),D(2)],[D(0),h,-2*h,h],
           [D(0),D(0),D(3),D(-2)],[D(0),D(0),-h,h]]
    first=[[v/h for v in old.derivative(s)] for s in shape]
    second=[[v/h for v in old.derivative(s)] for s in first]
    for e in range(elements):
        start=D(e)/elements
        n=[kappa*(1-start)*(2*eta+1+start)/2,-kappa*(eta+start)*h,-kappa*h*h/2]
        for i in range(4):
            a=2*e+i-2
            if a<0:continue
            for j in range(i+1):
                b=2*e+j-2
                if b<0:continue
                old.band_add(Kb,a,b,h*old.integrate(old.multiply(second[i],second[j])))
                old.band_add(Kg,a,b,h*old.integrate(old.multiply(n,old.multiply(first[i],first[j]))))
                old.band_add(M,a,b,h*old.integrate(old.multiply(shape[i],shape[j])))
    K=[{j:x+Kg[i].get(j,D(0)) for j,x in row.items()} for i,row in enumerate(Kb)]
    return K,M,Kb,Kg


def value(A,i,j):
    return A[max(i,j)].get(min(i,j),D(0))


def product(A,x):
    return [sum((value(A,i,j)*x[j] for j in range(max(0,i-3),min(len(x),i+4))),D(0)) for i in range(len(x))]


def dot(x,y):return sum((a*b for a,b in zip(x,y)),D(0))


def factor(K,M,shift):
    """Banded LDL with signed pivots; ambiguous tiny pivots cause refusal."""
    n=len(K);diag=[D(0)]*n;lower=[{} for _ in range(n)];negative=0
    for i in range(n):
        v=value(K,i,i)-shift*value(M,i,i)-sum((x*x*diag[k] for k,x in lower[i].items()),D(0))
        scale=max(D(1),abs(value(K,i,i)),abs(shift*value(M,i,i)))
        if abs(v)<D('1e-55')*scale:raise ArithmeticError('ambiguous LDL pivot')
        diag[i]=v;negative+=int(v<0)
        for j in range(i+1,min(n,i+4)):
            cross=sum((lower[j].get(k,D(0))*lower[i].get(k,D(0))*diag[k] for k in range(max(0,j-3),i)),D(0))
            lower[j][i]=(value(K,j,i)-shift*value(M,j,i)-cross)/v
    return diag,lower,negative


def solve_factor(f,rhs):
    diag,lower,_=f;n=len(rhs);forward=[D(0)]*n;x=[D(0)]*n
    for i in range(n):forward[i]=rhs[i]-sum((v*forward[j] for j,v in lower[i].items()),D(0))
    for i in reversed(range(n)):
        x[i]=forward[i]/diag[i]-sum((lower[j].get(i,D(0))*x[j] for j in range(i+1,min(n,i+4))),D(0))
    return x


def eigensystem(eta,kappa,elements,modes=3):
    with localcontext(context()):
        eta,kappa=D(eta),D(kappa)
        K,M,Kb,Kg=assemble(eta,kappa,elements)
        if type(modes) is not int or not 1<=modes<=min(3,len(K)):raise ValueError('first1..3 modes required')
        high=D(1)
        for _ in range(30):
            if factor(K,M,high)[2]>=modes:break
            high*=2
        else:raise ArithmeticError('eigenvalue search budget exhausted')
        rows=[];vectors=[]
        for rank in range(1,modes+1):
            lo,hi=D(0),high
            for _ in range(140):
                mid=(lo+hi)/2
                if factor(K,M,mid)[2]<rank:lo=mid
                else:hi=mid
                if hi-lo<=D('1e-26')*max(1,mid):break
            else:raise ArithmeticError('eigenvalue bisection exhausted')
            f=factor(K,M,lo-(hi-lo));x=[]
            for node in range(1,elements+1):
                s=D(node)/elements;x.extend((s*s,2*s))
            for _ in range(4):
                x=solve_factor(f,product(M,x));norm=dot(x,product(M,x)).sqrt();x=[v/norm for v in x]
            if x[-2]<0:x=[-v for v in x]
            mx,kx=product(M,x),product(K,x);mass=dot(x,mx);lam=dot(x,kx)/mass
            if not lo<=lam<=hi:raise ArithmeticError('Rayleigh quotient outside indexed bracket')
            residual=max(abs(a-lam*b) for a,b in zip(kx,mx))/max(D(1),max(abs(v) for v in kx),max(abs(lam*v) for v in mx))
            if residual>D('1e-25'):raise ArithmeticError('modal residual gate failed')
            bending,geometric=dot(x,product(Kb,x)),dot(x,product(Kg,x))
            full=[D(0),D(0),*x];vectors.append(x)
            rows.append({'rank':rank,'lambda':token(lam),'lambda_bracket':[token(lo),token(hi)],
                         'inertia_counts':[factor(K,M,lo)[2],factor(K,M,hi)[2]],
                         'mass_norm':token(mass),'bending_form':token(bending),'geometric_form':token(geometric),
                         'normalized_eigen_residual':token(residual),'vector':[token(v) for v in full],
                         'quarter_span_shape':[token(full[2*(j*elements//4)]) for j in range(5)] if elements%4==0 else None})
        orth=max((abs(dot(vectors[i],product(M,vectors[j]))) for i in range(modes) for j in range(i)),default=D(0))
        if orth>D('1e-25'):raise ArithmeticError('mass orthogonality gate failed')
        return {'elements':elements,'eta':token(eta),'kappa':token(kappa),'modes':rows,
                'maximum_mass_cross_inner_product':token(orth),'normalization':'integral_0^1 phi^2 ds=1; free-tip phi positive; arbitrary amplitude'}
