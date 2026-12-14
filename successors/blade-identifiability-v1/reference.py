"""Independent global-polynomial spectra and log-sigma finite differences."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from functools import lru_cache
import identify

old=identify.e.r.spectral


@lru_cache(maxsize=12)
def forms(eta,tau,order):
    basis=[p[1:] for p in old.exact_matrices(order,eta)[0]]
    zero=[[F(0)] for _ in basis];u=basis+zero;psi=zero+basis
    du=list(map(old.derivative,u));dp=list(map(old.derivative,psi))
    shear=[[a[i] if i<len(a) else F(0) for i in range(max(len(a),len(b)))] for a,b in zip(du,psi)]
    for row,b in zip(shear,psi):
        for i,v in enumerate(b):row[i]-=v
    weight=[eta+F(1,2),-eta,F(-1,2)]
    def integral(a,b,w=(F(1),)):
        return [[old.integral(old.multiply(list(w),old.multiply(x,y))) for y in b] for x in a]
    B,Q,T,U,P=integral(dp,dp),integral(shear,shear),integral(du,du,weight),integral(u,u),integral(psi,psi)
    n=2*order
    M=[[U[i][j]+tau*P[i][j] for j in range(n)] for i in range(n)]
    G=[[T[i][j]-tau*P[i][j] for j in range(n)] for i in range(n)]
    return B,Q,M,G


def spectrum(card,nu,kappa_s,order,harmonic,log_sigma_shift='0'):
    with localcontext(old.context()):
        eta,_,scale=old.physical(card,'3000');tau,sigma=identify.e.parameters(card,nu,kappa_s)
        B,Q,M,G=forms(eta,tau,order);sigma=identify.dec(sigma)*D(log_sigma_shift).exp();n=2*order
        K=[[identify.dec(B[i][j])+sigma*identify.dec(Q[i][j]) for j in range(n)] for i in range(n)]
        H=[[identify.dec(harmonic*harmonic*M[i][j]-G[i][j]) for j in range(n)] for i in range(n)]
        L=old.cholesky(K);columns=[old.forward(L,[H[i][j] for i in range(n)]) for j in range(n)]
        X=[[columns[j][i] for j in range(n)] for i in range(n)];C=[old.forward(L,row) for row in X]
        for i in range(n):
            for j in range(i):C[i][j]=C[j][i]=(C[i][j]+C[j][i])/2
        values,vectors,sweeps=old.jacobi(C);j=max(range(n),key=lambda j:values[j])
        if values[j]<=0:raise ArithmeticError('no positive first crossing')
        x=[D(0)]*n
        for i in reversed(range(n)):x[i]=(vectors[i][j]-sum((L[k][i]*x[k] for k in range(i+1,n)),D(0)))/L[i][i]
        kappa=1/values[j]
        elastic=sum((x[i]*K[i][j]*x[j] for i in range(n) for j in range(n)),D(0))
        shear=sigma*sum((x[i]*identify.dec(Q[i][j])*x[j] for i in range(n) for j in range(n)),D(0))
        sensitivity=shear/(2*elastic)
        kx=[sum((K[i][j]*x[j] for j in range(n)),D(0)) for i in range(n)]
        hx=[sum((H[i][j]*x[j] for j in range(n)),D(0)) for i in range(n)]
        residual=max(abs(a-kappa*b) for a,b in zip(kx,hx))/max(D(1),max(map(abs,kx)))
        return {'nu':nu,'order':order,'harmonic':harmonic,'log_sigma_shift':log_sigma_shift,
                'kappa':kappa,'rpm':60*(kappa*identify.dec(scale)).sqrt()/(2*identify.dec(old.PI)),
                'log_sigma_sensitivity':sensitivity,'log_sigma_sensitivity_exact':str(F(sensitivity)),
                'elastic_form':elastic,'weighted_shear_form':shear,'weak_residual':residual,
                'all_mu_descending':sorted(values,reverse=True),'jacobi_sweeps':sweeps,'vector':list(map(str,x))}


def finite_differences(card,nu,kappa_s,order,harmonic,steps):
    with localcontext(old.context()):
        rows=[]
        for delta in steps:
            plus=spectrum(card,nu,kappa_s,order,harmonic,delta)
            minus=spectrum(card,nu,kappa_s,order,harmonic,str(-D(delta)))
            derivative=(plus['rpm'].ln()-minus['rpm'].ln())/(2*D(delta))
            rows.append({'step':delta,'plus_rpm':plus['rpm'],'minus_rpm':minus['rpm'],'derivative':derivative})
        return {'steps':rows,'Richardson_derivative':(4*rows[1]['derivative']-rows[0]['derivative'])/3}
