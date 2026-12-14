"""Rotating Rayleigh flap model, retaining sectional mass AND spin energy."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import lru_cache
import importlib.util
from math import comb, isqrt
from pathlib import Path

@lru_cache(maxsize=None)
def module(relative):
    p=Path(__file__).resolve().parent.parent/relative
    spec=importlib.util.spec_from_file_location('rayleigh_parent_'+relative.replace('/','_').replace('.','_'),p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

base=module('blade-forced-response-v1/response.py')
critical=module('blade-critical-speeds-v1/critical.py')
modal=base.parent('modal.py')
spectral=base.parent('spectral.py')

def tau(card):
    g=card['geometry'];return F(g['thickness_m'])**2/(12*F(g['span_m'])**2)
def dec(q):return D(q.numerator)/D(q.denominator)
def modeflag(variant):
    if variant not in ('full_rayleigh','rotary_mass_only'):raise ValueError('unknown rotary variant')
    return int(variant=='full_rayleigh')

@lru_cache(maxsize=16)
def fe_matrices(eta,t,n,variant):
    flag=modeflag(variant);B,G,M=base.matrices(eta,n);h=D(1)/n;H=base.shapes(h)
    first=[[v/h for v in base.derivative(a)] for a in H];S=[{} for _ in range(2*n)]
    for e in range(n):
        for i in range(4):
            a=2*e+i-2
            if a<0:continue
            for j in range(i+1):
                b=2*e+j-2
                if b<0:continue
                S[a][b]=S[a].get(b,D(0))+h*base.integral(base.product(first[i],first[j])).r
    MT=[{j:v+t*S[i].get(j,D(0)) for j,v in row.items()} for i,row in enumerate(M)]
    GE=[{j:v-flag*t*S[i].get(j,D(0)) for j,v in row.items()} for i,row in enumerate(G)]
    return B,G,M,S,MT,GE

@lru_cache(maxsize=16)
def exact_matrices(eta,t,order,variant):
    flag=modeflag(variant);basis,B,G,M=spectral.exact_matrices(order,eta)
    first=[spectral.derivative(p) for p in basis]
    S=[[spectral.integral(spectral.multiply(a,b)) for b in first] for a in first]
    MT=[[M[i][j]+t*S[i][j] for j in range(order)] for i in range(order)]
    GE=[[G[i][j]-flag*t*S[i][j] for j in range(order)] for i in range(order)]
    return basis,B,G,M,S,MT,GE

def fe_roots(card,harmonic,n,variant,maximum_rpm):
    with localcontext(base.context()):
        p=modal.parameters(card,maximum_rpm);t=dec(tau(card));B,G,M,S,MT,GE=fe_matrices(p['eta'],t,n,variant)
        H=[{j:harmonic**2*modal.value(MT,i,j)-modal.value(GE,i,j) for j in row} for i,row in enumerate(B)]
        initial,end,brackets=critical.indexed_brackets(B,H,p['kappa']);roots=[]
        for rank,(lo,hi,nlo,nhi) in enumerate(brackets,1):
            if nhi-nlo!=1:raise ArithmeticError('repeated crossing eigenspace unresolved')
            f=modal.factor(B,H,lo-(hi-lo));x=[]
            for node in range(1,n+1):s=D(node)/n;x.extend((s*s,2*s))
            for _ in range(4):
                x=modal.solve_factor(f,modal.product(MT,x));norm=modal.dot(x,modal.product(MT,x)).sqrt();x=[v/norm for v in x]
            if x[-2]<0:x=[-v for v in x]
            bx,hx=modal.product(B,x),modal.product(H,x);k=modal.dot(x,bx)/modal.dot(x,hx)
            if not lo<=k<=hi:raise ArithmeticError('crossing quotient outside indexed bracket')
            residual=max(abs(a-k*b) for a,b in zip(bx,hx))/max(D(1),max(abs(v) for v in bx))
            if residual>D('1e-25'):raise ArithmeticError('FE crossing residual failed')
            roots.append({'rank':rank,'kappa':k,'kappa_bracket':[lo,hi],'inertia_bracket':[nlo,nhi],
                          'rpm':60*k.sqrt()*p['omega_scale']/(2*modal.PI),'normalized_weak_residual':residual,
                          'total_mass_norm':modal.dot(x,modal.product(MT,x)),'vector':[D(0),D(0),*x]})
        return {'variant':variant,'harmonic':harmonic,'elements':n,'crossings_count_with_multiplicity':end,
                'inertia_at_zero':initial,'inertia_at_cap':end,'roots':roots}

def polynomial_roots(card,harmonic,order,variant,maximum_rpm):
    with localcontext(spectral.context()):
        eta,cap,scale2=spectral.physical(card,maximum_rpm);t=tau(card)
        basis,B,G,M,S,MT,GE=exact_matrices(eta,t,order,variant)
        K=[[dec(v) for v in row] for row in B];mass=[[dec(v) for v in row] for row in MT]
        H=[[dec(harmonic**2*MT[i][j]-GE[i][j]) for j in range(order)] for i in range(order)]
        L=spectral.cholesky(K);columns=[spectral.forward(L,[H[i][j] for i in range(order)]) for j in range(order)]
        X=[[columns[j][i] for j in range(order)] for i in range(order)];C=[spectral.forward(L,row) for row in X]
        skew=max(abs(C[i][j]-C[j][i]) for i in range(order) for j in range(i))
        if skew>D('1e-60'):raise ArithmeticError('bending whitening lost symmetry')
        for i in range(order):
            for j in range(i):C[i][j]=C[j][i]=(C[i][j]+C[j][i])/2
        eigen,Q,sweeps=spectral.jacobi(C);cutoff=1/dec(cap)
        if min(abs(v-cutoff) for v in eigen)<D('1e-40'):raise ArithmeticError('unresolved range boundary root')
        roots=[]
        for rank,index in enumerate(sorted((i for i,v in enumerate(eigen) if v>cutoff),key=lambda i:eigen[i],reverse=True),1):
            a=[D(0)]*order
            for i in reversed(range(order)):a[i]=(Q[i][index]-sum((L[j][i]*a[j] for j in range(i+1,order)),D(0)))/L[i][i]
            norm=sum((a[i]*mass[i][j]*a[j] for i in range(order) for j in range(order)),D(0)).sqrt();a=[v/norm for v in a]
            k=1/eigen[index];ka=[sum((K[i][j]*a[j] for j in range(order)),D(0)) for i in range(order)];ha=[sum((H[i][j]*a[j] for j in range(order)),D(0)) for i in range(order)]
            residual=max(abs(x-k*y) for x,y in zip(ka,ha))/max(D(1),max(abs(v) for v in ka))
            if residual>D('1e-45'):raise ArithmeticError('polynomial crossing residual failed')
            roots.append({'rank':rank,'kappa':k,'rpm':60*(k*dec(scale2)).sqrt()/(2*dec(spectral.PI)),
                          'coefficients':a,'normalized_weak_residual':residual})
        return {'variant':variant,'harmonic':harmonic,'order':order,'crossings_count_with_multiplicity':len(roots),
                'all_mu_descending':sorted(eigen,reverse=True),'roots':roots,'jacobi_sweeps':sweeps,'transform_skew':skew}

def real_solve(A,b):
    """Independent real block partial-pivoting elimination, no complex LDL."""
    a=[[*row,v] for row,v in zip(A,b)];n=len(b)
    for k in range(n):
        pivot=max(range(k,n),key=lambda i:abs(a[i][k]))
        if abs(a[pivot][k])<D('1e-85'):raise ArithmeticError('ambiguous real pivot')
        a[k],a[pivot]=a[pivot],a[k]
        for i in range(k+1,n):
            v=a[i][k]/a[k][k];a[i][k]=D(0)
            for j in range(k+1,n+1):a[i][j]-=v*a[k][j]
    x=[D(0)]*n
    for i in reversed(range(n)):x[i]=(a[i][n]-sum((a[i][j]*x[j] for j in range(i+1,n)),D(0)))/a[i][i]
    return x

def exact_fe_field(u,n):
    h=F(1,n);v=[(F(0),F(0))]*2+[(F(x.r),F(x.i)) for x in u]
    H=[[F(1),F(0),F(-3),F(2)],[F(0),h,-2*h,h],[F(0),F(0),F(3),F(-2)],[F(0),F(0),-h,h]]
    return [(h,[tuple(sum((v[2*e+j][c]*H[j][k] for j in range(4)),F(0)) for c in (0,1)) for k in range(4)]) for e in range(n)]

def exact_polynomial_field(u,basis):
    return [(F(1),[tuple(sum((F((v.r,v.i)[c])*p[k] for v,p in zip(u,basis) if k<len(p)),F(0)) for c in (0,1)) for k in range(len(basis)+2)])]

def squared_bounds(pieces):
    lo=[F(0)]*3;hi=[F(0)]*3
    for h,coef in pieces:
        a=coef
        for rank in range(3):
            degree=len(a)-1
            controls=[tuple(sum((a[j][c]*F(comb(k,j),comb(degree,j)) for j in range(k+1)),F(0)) for c in (0,1)) for k in range(degree+1)]
            hi[rank]=max(hi[rank],*(x*x+y*y for x,y in controls))
            for t in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
                x,y=(sum((v[c]*t**j for j,v in enumerate(a)),F(0)) for c in (0,1))
                lo[rank]=max(lo[rank],x*x+y*y)
            a=[tuple(v[c]*j/h for c in (0,1)) for j,v in enumerate(a) if j] or [(F(0),F(0))]
    return lo,hi

def directed(q,upper=False):
    scale=10**36;m=isqrt(q.numerator*scale*scale//q.denominator);v=F(m,scale)
    return v+F(1,scale) if upper and v*v!=q else v
def rounded(q,upper=False):
    scale=10**36;v=q*scale;return F(-((-v.numerator)//v.denominator) if upper else v.numerator//v.denominator,scale)

def regimes(card,rpm,pieces):
    g,m=card['geometry'],card['material'];L,t,r0=(F(g[k]) for k in ('span_m','thickness_m','root_radius_m'))
    E,rho=F(m['youngs_modulus_Pa']),F(m['density_kg_m3']);omega=F(rpm)*2*spectral.PI/60
    axial=rho*omega**2*L**2*(r0/L+F(1,2))/E;lo,hi=squared_bounds(pieces);out=[]
    keys=('deflection_span_fraction','slope_rad','total_normal_strain');limits=[F(card['criteria'][k]) for k in ('max_deflection_span_fraction','max_slope_rad','max_normal_strain')]
    for force in (F(1),F(50)):
        lower=[];upper=[]
        for j in range(3):
            factor=force if j<2 else force*t/(2*L)
            lower.append(rounded(factor*directed(lo[j])))
            upper.append(rounded((axial if j==2 else 0)+factor*directed(hi[j],True),True))
        within=all(u<=c for u,c in zip(upper,limits)) and L/t>=F(card['criteria']['min_slenderness']) and axial<=limits[2]
        outside=any(v>c for v,c in zip(lower,limits))
        out.append({'force_N':str(force),'status':'WITHIN_AUTHORED_LINEAR_REGIME' if within else 'OUTSIDE_AUTHORED_LINEAR_REGIME' if outside else 'INDETERMINATE',
                    'bounds':{key:{'lower':dec(l),'upper':dec(u),'limit':dec(c)} for key,l,u,c in zip(keys,lower,upper,limits)}})
    return out

def energy_parts(p,u,G,M,S,at,variant,t):
    q=[]
    for A in (G,M,S):q.append(sum((u[i].conj()*at(A,i,j)*u[j] for i in range(len(u)) for j in range(len(u))),base.Z()).r)
    qg,qm,qs=q;scale=p['EI']/p['L']/4
    return {'component_forms':{'tension_geometric':qg,'translational_mass':qm,'section_slope':qs},
            'energy_decomposition_J':{'translational_kinetic':scale*p['drive2']*qm,'rotary_kinetic':scale*p['drive2']*t*qs,
                                      'tension_potential':scale*p['kappa']*qg,'section_spin_potential':-modeflag(variant)*scale*p['kappa']*t*qs}}

def forced_FE(card,case,lambda0,n):
    with localcontext(base.context()):
        variant=case['variant'];p=base.physical(card,case['rpm'],case['harmonic'],case['zeta_ref'],lambda0);t=dec(tau(card))
        B,G,M,S,MT,GE=fe_matrices(p['eta'],t,n,variant)
        A=[{j:base.Z(v+p['kappa']*GE[i].get(j,D(0))-p['drive2']*MT[i].get(j,D(0)),p['gamma']*MT[i].get(j,D(0))) for j,v in row.items()} for i,row in enumerate(B)]
        ell=base.load(n,case['load_shape']);u=base.band_solve(A,[p['force_scale']*v for v in ell]);u=[base.decoded(v.pair()) for v in u]
        pieces=base.fe_pieces(u,n);at=lambda A,i,j:A[max(i,j)].get(min(i,j),base.Z())
        out=base.summarize(p,u,ell,A,B,GE,MT,pieces,at);out.update(energy_parts(p,u,G,M,S,at,variant,t))
        if n==64:out['vector']=[v.pair() for v in u];out['regime_by_force']=regimes(card,case['rpm'],exact_fe_field(u,n))
        return out

def forced_polynomial(card,case,lambda0,order):
    with localcontext(spectral.context()):
        variant=case['variant'];eta,k,scale2=spectral.physical(card,case['rpm']);t=dec(tau(card))
        p=base.physical(card,case['rpm'],case['harmonic'],case['zeta_ref'],lambda0);p.update(eta=dec(eta),kappa=dec(k),omega_scale=dec(scale2).sqrt(),drive2=dec(k)*case['harmonic']**2)
        p['gamma']=2*D(case['zeta_ref'])*D(lambda0).sqrt()*p['drive2'].sqrt();p['drive_omega']=p['drive2'].sqrt()*p['omega_scale']
        basis,*matrices=exact_matrices(eta,tau(card),order,variant);B,G,M,S,MT,GE=[[[dec(v) for v in row] for row in A] for A in matrices]
        shape=[F(1)] if case['load_shape']=='uniform' else [F(0),F(2)];ell=[dec(spectral.integral(spectral.multiply(v,shape))) for v in basis]
        re=[[B[i][j]+p['kappa']*GE[i][j]-p['drive2']*MT[i][j] for j in range(order)] for i in range(order)];im=[[p['gamma']*v for v in row] for row in MT]
        block=[[*re[i],*(-v for v in im[i])] for i in range(order)]+[[*im[i],*re[i]] for i in range(order)]
        x=real_solve(block,[p['force_scale']*v for v in ell]+[D(0)]*order);u=[base.decoded(base.Z(x[i],x[i+order]).pair()) for i in range(order)]
        exact=exact_polynomial_field(u,basis);coef=[base.Z(dec(v[0]),dec(v[1])) for v in exact[0][1]];pieces=[(D(0),D(1),coef)]
        A=[[base.Z(re[i][j],im[i][j]) for j in range(order)] for i in range(order)];at=lambda A,i,j:A[i][j]
        out=base.summarize(p,u,ell,A,B,GE,MT,pieces,at,band=False);out.update(energy_parts(p,u,G,M,S,at,variant,t))
        if order==24:out['coefficients']=[v.pair() for v in u];out['regime_by_force']=regimes(card,case['rpm'],exact)
        return out
