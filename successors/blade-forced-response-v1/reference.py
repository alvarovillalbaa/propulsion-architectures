"""Independent exact polynomial assembly and real block Gaussian elimination."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import response as r

def eliminate(A,b):
    n=len(b); a=[[*row,value] for row,value in zip(A,b)]
    for k in range(n):
        pivot=max(range(k,n),key=lambda i:abs(a[i][k]))
        if abs(a[pivot][k])<D('1e-85'): raise ArithmeticError('ambiguous dense real pivot')
        a[k],a[pivot]=a[pivot],a[k]
        for i in range(k+1,n):
            ratio=a[i][k]/a[k][k]; a[i][k]=D(0)
            for j in range(k+1,n+1): a[i][j]-=ratio*a[k][j]
    x=[D(0)]*n
    for i in reversed(range(n)):x[i]=(a[i][n]-sum((a[i][j]*x[j] for j in range(i+1,n)),D(0)))/a[i][i]
    return x

def solve(card,rpm,harmonic,zeta,lambda0,shape,order):
    spectral=r.parent('spectral.py')
    with localcontext(spectral.context()):
        # Independent rational physical conversion, not the FE spin conversion.
        eta,kappa,scale2=spectral.physical(card,rpm)
        p=r.physical(card,rpm,harmonic,zeta,lambda0)
        p.update(eta=r.dec(eta),kappa=r.dec(kappa),omega_scale=r.dec(scale2).sqrt(),drive2=r.dec(kappa)*harmonic**2)
        p['drive_omega']=p['drive2'].sqrt()*p['omega_scale']
        p['gamma']=2*D(zeta)*D(lambda0).sqrt()*p['drive2'].sqrt()
        basis,B,G,M=spectral.exact_matrices(order,eta)
        B,G,M=[[[r.dec(v) for v in row] for row in matrix] for matrix in (B,G,M)]
        load=[F(1)] if shape=='uniform' else [F(0),F(2)]
        ell=[r.dec(spectral.integral(spectral.multiply(v,load))) for v in basis]
        real=[[B[i][j]+p['kappa']*G[i][j]-p['drive2']*M[i][j] for j in range(order)] for i in range(order)]
        imag=[[p['gamma']*v for v in row] for row in M]
        block=[[*(real[i]),*(-v for v in imag[i])] for i in range(order)]+[[*(imag[i]),*(real[i])] for i in range(order)]
        x=eliminate(block,[p['force_scale']*v for v in ell]+[D(0)]*order)
        u=[r.decoded(r.Z(x[i],x[i+order]).pair()) for i in range(order)]
        A=[[r.Z(real[i][j],imag[i][j]) for j in range(order)] for i in range(order)]
        coef=[sum((u[j]*r.dec(basis[j][k]) for j in range(order) if k<len(basis[j])),r.Z()) for k in range(order+2)]
        # Quantized coefficients define the independently bounded finite field.
        coef=[r.decoded(v.pair()) for v in coef]; pieces=[(D(0),D(1),coef)]
        out=r.summarize(p,u,ell,A,B,G,M,pieces,lambda A,i,j:A[i][j],band=False)
        if order==24:out['coefficients']=[v.pair() for v in u];out['power_polynomial']=[v.pair() for v in coef]
        return out,p,pieces
