"""Independent global-polynomial crossing spectrum with bending whitening."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import importlib.util
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def parent():
    p=Path(__file__).resolve().parent.parent/'blade-modes-v1/spectral.py'
    spec=importlib.util.spec_from_file_location('frozen_flap_polynomials',p)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def spectrum(eta,kappa_cap,order,harmonic,scale_squared):
    old=parent()
    with localcontext(old.context()):
        eta,cap=F(eta),F(kappa_cap)
        if type(order) is not int or order not in (4,8,12,18,24) or type(harmonic) is not int or harmonic not in (1,2,3) or cap<=0:
            raise ValueError('bounded spectrum inputs required')
        basis,kb,g,mass=old.exact_matrices(order,eta)
        K=[[old.dec(x) for x in row] for row in kb];M=[[old.dec(x) for x in row] for row in mass]
        B=[[old.dec(harmonic*harmonic*mass[i][j]-g[i][j]) for j in range(order)] for i in range(order)]
        # B may be indefinite. The positive metric is Kb, not B.
        L=old.cholesky(K)
        columns=[old.forward(L,[B[i][j] for i in range(order)]) for j in range(order)]
        X=[[columns[j][i] for j in range(order)] for i in range(order)]
        C=[old.forward(L,row) for row in X]
        skew=max(abs(C[i][j]-C[j][i]) for i in range(order) for j in range(i))
        if skew>D('1e-60'):raise ArithmeticError('critical bending-transform skew gate failed')
        for i in range(order):
            for j in range(i):C[i][j]=C[j][i]=(C[i][j]+C[j][i])/2
        eigen,Q,sweeps=old.jacobi(C);indices=sorted(range(order),key=lambda i:eigen[i],reverse=True)
        cutoff=1/old.dec(cap)
        if min(abs(eigen[i]-cutoff) for i in indices)<D('1e-40'):
            raise ArithmeticError('unresolved critical root at range boundary')
        selected=[i for i in indices if eigen[i]>cutoff];roots=[]
        for rank,index in enumerate(selected,1):
            a=[D(0)]*order
            for i in reversed(range(order)):
                a[i]=(Q[i][index]-sum((L[j][i]*a[j] for j in range(i+1,order)),D(0)))/L[i][i]
            norm=sum((a[i]*M[i][j]*a[j] for i in range(order) for j in range(order)),D(0)).sqrt();a=[v/norm for v in a]
            phi=[D(0)]*(order+2)
            for i,p in enumerate(basis):
                for j,c in enumerate(p):phi[j]+=a[i]*old.dec(c)
            if old.evaluate(phi,D(1))<0:a=[-v for v in a];phi=[-v for v in phi]
            kappa=1/eigen[index];rpm=60*(kappa*old.dec(F(scale_squared))).sqrt()/(2*old.dec(old.PI))
            ka=[sum((K[i][j]*a[j] for j in range(order)),D(0)) for i in range(order)]
            ba=[sum((B[i][j]*a[j] for j in range(order)),D(0)) for i in range(order)]
            residual=max(abs(x-kappa*y) for x,y in zip(ka,ba))/max(D(1),max(abs(v) for v in ka),max(abs(kappa*v) for v in ba))
            if residual>D('1e-45'):raise ArithmeticError('critical polynomial eigen residual failed')
            u=sum((v/D(i+1) for i,v in enumerate(phi)),D(0));t=sum((2*v/D(i+2) for i,v in enumerate(phi)),D(0))
            roots.append({'rank':rank,'mu':eigen[index],'kappa':kappa,'rpm':rpm,'frequency_Hz':D(harmonic)*rpm/60,
                          'coefficients':a,'polynomial':phi,'quarter_span_shape':[old.evaluate(phi,D(i)/4) for i in range(5)],
                          'uniform_load_overlap':u,'outward_triangular_load_overlap':t,'normalized_weak_residual':residual})
        return {'harmonic':harmonic,'order':order,'kappa_cap':old.dec(cap),'cutoff_mu':cutoff,
                'all_mu_descending':[eigen[i] for i in indices],'range_boundary_margin':min(abs(v-cutoff) for v in eigen),
                'crossings_count_with_multiplicity':len(selected),'roots':roots,'jacobi_sweeps':sweeps,'transform_skew':skew}
