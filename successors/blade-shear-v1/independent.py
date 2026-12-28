"""Exact global two-field polynomial forms and dense real-block reference."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from functools import lru_cache
import engine as e

@lru_cache(maxsize=16)
def matrices(eta,tau,sigma,order):
    old=e.r.spectral;basis=[p[1:] for p in old.exact_matrices(order,eta)[0]]
    u=[*basis,*[[F(0)] for _ in basis]];psi=[*[[F(0)] for _ in basis],*basis]
    du=[old.derivative(p) for p in u];dp=[old.derivative(p) for p in psi]
    shear=[e.subtract(a,b) for a,b in zip(du,psi)];q=[eta+F(1,2),-eta,F(-1,2)]
    def form(a,b,weight=(F(1),)):return [[old.integral(old.multiply(list(weight),old.multiply(x,y))) for y in b] for x in a]
    forms={'bending':form(dp,dp),'shear':form(shear,shear),'tension':form(du,du,q),'translation':form(u,u),'rotation':form(psi,psi)}
    B,Q,T,U,P=(forms[k] for k in ('bending','shear','tension','translation','rotation'));n=2*order
    K=[[B[i][j]+sigma*Q[i][j] for j in range(n)] for i in range(n)]
    M=[[U[i][j]+tau*P[i][j] for j in range(n)] for i in range(n)]
    G=[[T[i][j]-tau*P[i][j] for j in range(n)] for i in range(n)]
    return basis,K,M,G,forms

def roots(card,nu,kappa_s,order,harmonic,maximum_rpm):
    old=e.r.spectral
    with localcontext(old.context()):
        eta,cap,scale2=old.physical(card,maximum_rpm);tau,sigma=e.parameters(card,nu,kappa_s);basis,K,M,G,_=matrices(eta,tau,sigma,order);n=2*order
        K=[[e.dec(v) for v in row] for row in K];H=[[e.dec(harmonic**2*M[i][j]-G[i][j]) for j in range(n)] for i in range(n)]
        L=old.cholesky(K);columns=[old.forward(L,[H[i][j] for i in range(n)]) for j in range(n)];X=[[columns[j][i] for j in range(n)] for i in range(n)];C=[old.forward(L,row) for row in X]
        skew=max(abs(C[i][j]-C[j][i]) for i in range(n) for j in range(i))
        if skew>D('1e-60'):raise ArithmeticError('elastic whitening skew gate failed')
        for i in range(n):
            for j in range(i):C[i][j]=C[j][i]=(C[i][j]+C[j][i])/2
        values,Q,sweeps=old.jacobi(C);cutoff=1/e.dec(cap)
        if min(abs(v-cutoff) for v in values)<D('1e-40'):raise ArithmeticError('unresolved cap crossing')
        records=[]
        for rank,j in enumerate(sorted((i for i,v in enumerate(values) if v>cutoff),key=lambda i:values[i],reverse=True),1):
            x=[D(0)]*n
            for i in reversed(range(n)):x[i]=(Q[i][j]-sum((L[k][i]*x[k] for k in range(i+1,n)),D(0)))/L[i][i]
            kappa=1/values[j];kx=[sum((K[i][j]*x[j] for j in range(n)),D(0)) for i in range(n)];hx=[sum((H[i][j]*x[j] for j in range(n)),D(0)) for i in range(n)]
            residual=max(abs(a-kappa*b) for a,b in zip(kx,hx))/max(D(1),max(abs(v) for v in kx))
            if residual>D('1e-45'):raise ArithmeticError('dense crossing residual gate failed')
            records.append({'rank':rank,'kappa':kappa,'rpm':60*(kappa*e.dec(scale2)).sqrt()/(2*e.dec(old.PI)),'normalized_weak_residual':residual})
        return {'nu':nu,'order':order,'harmonic':harmonic,'crossings_count_with_multiplicity':len(records),'roots':records,'all_mu_descending':sorted(values,reverse=True),'transform_skew':skew,'jacobi_sweeps':sweeps}

def exact_fields(x,basis):
    n=len(basis);polynomials=[]
    for offset in (0,n):polynomials.append([tuple(sum((F((x[offset+j].r,x[offset+j].i)[c])*basis[j][k] for j in range(n) if k<len(basis[j])),F(0)) for c in (0,1)) for k in range(n+1)])
    return [(F(1),*polynomials)]

def response(card,case,lambda0,order,kappa_s):
    old=e.r.spectral;z=e.z
    with localcontext(old.context()):
        eta,k,scale2=old.physical(card,case['rpm']);tf,sf=e.parameters(card,case['nu'],kappa_s);tau,sigma=e.dec(tf),e.dec(sf)
        basis,K,M,G,forms=matrices(eta,tf,sf,order);K,M,G=[[[e.dec(v) for v in row] for row in A] for A in (K,M,G)];forms={key:[[e.dec(v) for v in row] for row in A] for key,A in forms.items()};n=2*order
        p=z.physical(card,case['rpm'],case['harmonic'],case['zeta_ref'],lambda0);p.update(eta=e.dec(eta),kappa=e.dec(k),drive2=case['harmonic']**2*e.dec(k),omega_scale=e.dec(scale2).sqrt());p['gamma']=2*D(case['zeta_ref'])*D(lambda0).sqrt()*p['drive2'].sqrt();p['drive_omega']=p['drive2'].sqrt()*p['omega_scale']
        shape=[F(1)] if case['load_shape']=='uniform' else [F(0),F(2)];ell=[e.dec(old.integral(old.multiply(v,shape))) for v in basis]+[D(0)]*order
        re=[[K[i][j]+p['kappa']*G[i][j]-p['drive2']*M[i][j] for j in range(n)] for i in range(n)];im=[[p['gamma']*v for v in row] for row in M]
        block=[[*re[i],*(-v for v in im[i])] for i in range(n)]+[[*im[i],*re[i]] for i in range(n)];solution=e.r.real_solve(block,[p['force_scale']*v for v in ell]+[D(0)]*n)
        x=[z.decoded(z.Z(solution[i],solution[i+n]).pair()) for i in range(n)];A=[[z.Z(re[i][j],im[i][j]) for j in range(n)] for i in range(n)];exact=exact_fields(x,basis)
        def probe(s,rotation):
            a=exact[0][1+int(rotation)];return z.Z(e.dec(sum((v[0]*F(s)**j for j,v in enumerate(a)),F(0))),e.dec(sum((v[1]*F(s)**j for j,v in enumerate(a)),F(0))))
        out=e.summarize(p,x,A,forms,ell,sigma,tau,lambda A,i,j:A[i][j],False,probe)
        if order==24:out['coefficients']=[v.pair() for v in x];out['regime_by_force']=e.shear_regimes(card,case['rpm'],exact)
        return out
