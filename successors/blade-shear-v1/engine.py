"""Two-field rotating Timoshenko beam: compatible Hermite/P2 finite elements."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from functools import lru_cache
import importlib.util
from pathlib import Path

@lru_cache(maxsize=None)
def parent():
    p=Path(__file__).resolve().parent.parent/'blade-rayleigh-v1/engine.py'
    spec=importlib.util.spec_from_file_location('shear_frozen_rayleigh',p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

r=parent();z=r.base
BW=6
def dec(q):return D(q.numerator)/D(q.denominator)
def derivative(a):return [j*v for j,v in enumerate(a) if j] or [D(0)]
def multiply(a,b):
    c=[D(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]+=x*y
    return c
def integral(a):return sum((v/D(i+1) for i,v in enumerate(a)),D(0))
def subtract(a,b):return [(a[i] if i<len(a) else 0)-(b[i] if i<len(b) else 0) for i in range(max(len(a),len(b)))]
def val(A,i,j):return A[max(i,j)].get(min(i,j),D(0))
def mv(A,x):return [sum((val(A,i,j)*x[j] for j in range(max(0,i-BW),min(len(x),i+BW+1))),D(0)) for i in range(len(x))]
def dot(x,y):return sum((a*b for a,b in zip(x,y)),D(0))

def parameters(card,nu,kappa_s):
    nu,kappa_s=F(nu),F(kappa_s)
    if not -1<nu<F(1,2) or not 0<kappa_s<=1:raise ValueError('isotropic shear inputs outside authored domain')
    g=card['geometry'];L,t=F(g['span_m']),F(g['thickness_m'])
    return r.tau(card),12*kappa_s/(2*(1+nu))*(L/t)**2

def local_shapes(n):
    h=D(1)/n;H=z.shapes(h)
    u=[H[0],H[1],[D(0)],[D(0)],H[2],H[3],[D(0)]]
    psi=[[D(0)],[D(0)],[D(1),D(-3),D(2)],[D(0),D(4),D(-4)],[D(0)],[D(0)],[D(0),D(-1),D(2)]]
    return u,psi

@lru_cache(maxsize=24)
def fe_matrices(eta,tau,sigma,n):
    if type(n) is not int or n<2 or n>128 or n&(n-1):raise ValueError('power-of-two mesh2..128 required')
    h=D(1)/n;u,psi=local_shapes(n);du=[[v/h for v in derivative(a)] for a in u];dp=[[v/h for v in derivative(a)] for a in psi]
    shear=[subtract(a,b) for a,b in zip(du,psi)];free=[i for i in range(4*n+3) if i not in (0,2)];index={v:i for i,v in enumerate(free)}
    forms={name:[{} for _ in free] for name in ('bending','shear','tension','translation','rotation')}
    local={name:[[integral(multiply(a,b))*h for b in p] for a in p] for name,p in (('bending',dp),('shear',shear),('translation',u),('rotation',psi))}
    for e in range(n):
        start=D(e)/n;q=[eta+D('.5')-eta*start-start*start/2,-(eta+start)*h,-h*h/2]
        for i in range(7):
            gi=4*e+i
            if gi not in index:continue
            a=index[gi]
            for j in range(i+1):
                gj=4*e+j
                if gj not in index:continue
                b=index[gj]
                for name,A in forms.items():
                    value=h*integral(multiply(q,multiply(du[i],du[j]))) if name=='tension' else local[name][i][j]
                    A[a][b]=A[a].get(b,D(0))+value
    B,Q,T,U,P=(forms[k] for k in ('bending','shear','tension','translation','rotation'))
    K=[{j:v+sigma*Q[i][j] for j,v in row.items()} for i,row in enumerate(B)]
    M=[{j:v+tau*P[i][j] for j,v in row.items()} for i,row in enumerate(U)]
    G=[{j:v-tau*P[i][j] for j,v in row.items()} for i,row in enumerate(T)]
    return K,M,G,forms,free

def load(n,shape):
    if shape not in ('uniform','triangular'):raise ValueError('unknown spatial load')
    u,_=local_shapes(n);h=D(1)/n;free=[i for i in range(4*n+3) if i not in (0,2)];index={v:i for i,v in enumerate(free)};out=[D(0)]*len(free)
    for e in range(n):
        f=[D(1)] if shape=='uniform' else [2*D(e)/n,2*h]
        for j,a in enumerate(u):
            if 4*e+j in index:out[index[4*e+j]]+=h*integral(multiply(f,a))
    return out

def factor(K,M,shift):
    n=len(K);d=[];L=[{} for _ in K];negative=0
    for i in range(n):
        v=val(K,i,i)-shift*val(M,i,i)-sum((a*a*d[k] for k,a in L[i].items()),D(0))
        if abs(v)<D('1e-55')*max(D(1),abs(val(K,i,i)),abs(shift*val(M,i,i))):raise ArithmeticError('ambiguous real band pivot')
        d.append(v);negative+=int(v<0)
        for j in range(i+1,min(n,i+BW+1)):
            cross=sum((L[j].get(k,D(0))*L[i].get(k,D(0))*d[k] for k in range(max(0,j-BW),i)),D(0))
            L[j][i]=(val(K,j,i)-shift*val(M,j,i)-cross)/v
    return d,L,negative
def solve_factor(f,b):
    d,L,_=f;y=[];x=[D(0)]*len(b)
    for i,v in enumerate(b):y.append(v-sum((a*y[j] for j,a in L[i].items()),D(0)))
    for i in reversed(range(len(b))):x[i]=y[i]/d[i]-sum((L[j].get(i,D(0))*x[j] for j in range(i+1,min(len(b),i+BW+1))),D(0))
    return x
def complex_solve(A,b):
    n=len(A);d=[];L=[{} for _ in A]
    for i in range(n):
        v=val(A,i,i)-sum((a*a*d[k] for k,a in L[i].items()),z.Z())
        if abs(v)<D('1e-55')*max(D(1),abs(val(A,i,i))):raise ArithmeticError('ambiguous complex band pivot')
        d.append(v)
        for j in range(i+1,min(n,i+BW+1)):
            cross=sum((L[j].get(k,z.Z())*L[i].get(k,z.Z())*d[k] for k in range(max(0,j-BW),i)),z.Z())
            L[j][i]=(val(A,j,i)-cross)/v
    y=[];x=[z.Z() for _ in b]
    for i,v in enumerate(b):y.append(v-sum((a*y[j] for j,a in L[i].items()),z.Z()))
    for i in reversed(range(n)):x[i]=y[i]/d[i]-sum((L[j].get(i,z.Z())*x[j] for j in range(i+1,min(n,i+BW+1))),z.Z())
    return x

def fe_fields(x,n):
    full=[z.Z() for _ in range(4*n+3)];free=[i for i in range(4*n+3) if i not in (0,2)]
    for i,v in zip(free,x):full[i]=v
    u,psi=local_shapes(n);pieces=[]
    for e in range(n):
        pieces.append(([sum((full[4*e+j]*u[j][k] for j in range(7) if k<len(u[j])),z.Z()) for k in range(4)],
                       [sum((full[4*e+j]*psi[j][k] for j in range(7) if k<len(psi[j])),z.Z()) for k in range(3)]))
    return pieces

def exact_fields(x,n):
    # All operations exact on saved decimal vector coefficients,including root slope.
    h=F(1,n);free=[i for i in range(4*n+3) if i not in (0,2)];v=[(F(0),F(0))]*(4*n+3)
    for i,a in zip(free,x):v[i]=(F(a.r),F(a.i))
    H=[[F(1),F(0),F(-3),F(2)],[F(0),h,-2*h,h],[F(0)],[F(0)],[F(0),F(0),F(3),F(-2)],[F(0),F(0),-h,h],[F(0)]]
    P=[[F(0)],[F(0)],[F(1),F(-3),F(2)],[F(0),F(4),F(-4)],[F(0)],[F(0)],[F(0),F(-1),F(2)]]
    return [(h,*[[tuple(sum((v[4*e+j][c]*poly[j][k] for j in range(7) if k<len(poly[j])),F(0)) for c in (0,1)) for k in range(degree)] for poly,degree in ((H,4),(P,3))]) for e in range(n)]

def shear_regimes(card,rpm,pieces):
    """Exact Bernstein envelopes of displacement,slope,rotation,shear,normal strain."""
    fields=[[] for _ in range(5)]
    for h,u,p in pieces:
        du=[tuple(j*v[c]/h for c in (0,1)) for j,v in enumerate(u) if j] or [(F(0),F(0))]
        dp=[tuple(j*v[c]/h for c in (0,1)) for j,v in enumerate(p) if j] or [(F(0),F(0))]
        shear=[tuple((du[j][c] if j<len(du) else 0)-(p[j][c] if j<len(p) else 0) for c in (0,1)) for j in range(max(len(du),len(p)))]
        for target,a in zip(fields,(u,du,p,shear,dp)):target.append((F(1),a))
    bounds=[r.squared_bounds(a) for a in fields]
    g,m=card['geometry'],card['material'];L,t,r0=(F(g[k]) for k in ('span_m','thickness_m','root_radius_m'));omega=F(rpm)*2*r.spectral.PI/60
    axial=F(m['density_kg_m3'])*omega**2*L**2*(r0/L+F(1,2))/F(m['youngs_modulus_Pa'])
    keys=('deflection_span_fraction','slope_rad','section_rotation_rad','mean_shear_strain','total_normal_strain');limits=[F('.05'),F('.1'),F('.1'),F('.005'),F('.005')];rows=[]
    for force in (F(1),F(50)):
        lower=[];upper=[]
        for rank,(lo,hi) in enumerate(bounds):
            factor=force*(t/(2*L) if rank==4 else 1)
            lower.append(r.rounded(factor*r.directed(lo[0])))
            upper.append(r.rounded((axial if rank==4 else 0)+factor*r.directed(hi[0],True),True))
        within=all(a<=b for a,b in zip(upper,limits)) and axial<=limits[-1] and L/t>=10
        outside=any(a>b for a,b in zip(lower,limits))
        rows.append({'force_N':str(force),'status':'WITHIN_AUTHORED_LINEAR_REGIME' if within else 'OUTSIDE_AUTHORED_LINEAR_REGIME' if outside else 'INDETERMINATE',
                     'bounds':{k:{'lower':dec(a),'upper':dec(b),'limit':dec(c)} for k,a,b,c in zip(keys,lower,upper,limits)}})
    return rows

def summarize(p,x,A,forms,ell,sigma,tau,at,band,probe):
    n=len(x)
    def product(A,i):return sum((at(A,i,j)*x[j] for j in (range(max(0,i-BW),min(n,i+BW+1)) if band else range(n))),z.Z())
    q={key:sum((x[i].conj()*product(matrix,i) for i in range(n)),z.Z()).r for key,matrix in forms.items()}
    rhs=[p['force_scale']*v for v in ell];weak=max(abs(product(A,i)-rhs[i]) for i in range(n))/max(abs(v) for v in rhs)
    k=q['bending']+sigma*q['shear']+p['kappa']*(q['tension']-tau*q['rotation']);mass=q['translation']+tau*q['rotation'];work=sum((v.conj()*f for v,f in zip(x,rhs)),z.Z());scale=p['EI']/p['L']/4
    pin=2*scale*p['drive_omega']*work.i;pdiss=2*scale*p['drive_omega']*p['gamma']*mass
    return {'forms':q,'probes_u':[probe(D(i)/8,False).pair() for i in range(9)],'probes_psi':[probe(D(i)/8,True).pair() for i in range(9)],'scaled_weak_residual':weak,
            'average_energy_J':{'bending':scale*q['bending'],'shear':scale*sigma*q['shear'],'tension':scale*p['kappa']*q['tension'],'section_spin':-scale*p['kappa']*tau*q['rotation'],'translational_kinetic':scale*p['drive2']*q['translation'],'rotary_kinetic':scale*p['drive2']*tau*q['rotation']},
            'average_power_W':{'input':pin,'dissipated':pdiss},'power_relative_gap':abs(pin-pdiss)/max(D('1e-80'),abs(pdiss)),
            'real_dynamic_identity_relative_gap':abs(k-p['drive2']*mass-work.r)/max(D('1e-80'),abs(k),abs(p['drive2']*mass),abs(work.r))}

def fe_response(card,case,lambda0,n,kappa_s):
    with localcontext(z.context()):
        tf,sf=parameters(card,case['nu'],kappa_s);tau,sigma=dec(tf),dec(sf);p=z.physical(card,case['rpm'],case['harmonic'],case['zeta_ref'],lambda0)
        K,M,G,forms,free=fe_matrices(p['eta'],tau,sigma,n)
        A=[{j:z.Z(v+p['kappa']*G[i][j]-p['drive2']*M[i][j],p['gamma']*M[i][j]) for j,v in row.items()} for i,row in enumerate(K)];ell=load(n,case['load_shape'])
        x=complex_solve(A,[p['force_scale']*v for v in ell]);x=[z.decoded(v.pair()) for v in x];pieces=fe_fields(x,n)
        def probe(s,rotation):
            e=min(n-1,int(s*n));a=pieces[e][int(rotation)];return z.evaluate(a,s*n-e)
        out=summarize(p,x,A,forms,ell,sigma,tau,lambda A,i,j:val(A,i,j),True,probe)
        if n==64:out['vector']=[v.pair() for v in x];out['regime_by_force']=shear_regimes(card,case['rpm'],exact_fields(x,n))
        return out

def fe_roots(card,nu,kappa_s,n,harmonic,maximum_rpm):
    with localcontext(z.context()):
        t,s=parameters(card,nu,kappa_s);p=r.modal.parameters(card,maximum_rpm);K,M,G,_,free=fe_matrices(p['eta'],dec(t),dec(s),n)
        H=[{j:harmonic**2*M[i][j]-G[i][j] for j in row} for i,row in enumerate(K)];cap=p['kappa'];initial=factor(K,H,D(0))[2];end=factor(K,H,cap)[2];roots=[]
        if initial:raise ArithmeticError('nonpositive zero-spin elastic metric')
        for rank in range(1,end+1):
            lo,hi=D(0),cap
            for _ in range(160):
                for fraction in (D('.5'),D('.375'),D('.625'),D('.3125'),D('.6875')):
                    mid=lo+fraction*(hi-lo)
                    try:count=factor(K,H,mid)[2];break
                    except ArithmeticError:continue
                else:raise ArithmeticError('all inertia split points ambiguous')
                if count<rank:lo=mid
                else:hi=mid
                if hi-lo<=D('1e-26')*max(D(1),mid):break
            else:raise ArithmeticError('crossing bisection exhausted')
            if factor(K,H,hi)[2]-factor(K,H,lo)[2]!=1:raise ArithmeticError('repeated crossing unresolved')
            seed=[]
            for gi in free:
                node,kind=divmod(gi,4);s0=D(node)/n
                seed.append(s0*s0 if kind==0 else 2*s0 if kind in (1,2) else 2*(s0+D('.5')/n))
            f=factor(K,H,lo-(hi-lo));x=seed
            for _ in range(4):x=solve_factor(f,mv(M,x));norm=dot(x,mv(M,x)).sqrt();x=[v/norm for v in x]
            k=dot(x,mv(K,x))/dot(x,mv(H,x));kx,hx=mv(K,x),mv(H,x);res=max(abs(a-k*b) for a,b in zip(kx,hx))/max(D(1),max(abs(a) for a in kx))
            if not lo<=k<=hi or res>D('1e-25'):raise ArithmeticError('crossing quotient/residual failed')
            roots.append({'rank':rank,'kappa':k,'kappa_bracket':[lo,hi],'rpm':60*k.sqrt()*p['omega_scale']/(2*r.modal.PI),'normalized_weak_residual':res,'total_mass_norm':dot(x,mv(M,x))})
        return {'nu':nu,'elements':n,'harmonic':harmonic,'crossings_count_with_multiplicity':end,'roots':roots}
