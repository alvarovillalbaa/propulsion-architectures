"""Independent exact-integral polynomial Ritz basis and dense Jacobi spectrum."""
from decimal import Context, Decimal as D, localcontext, ROUND_HALF_EVEN
from fractions import Fraction as F
from functools import lru_cache

PI=F('3.1415926535897932384626433832795028841971693993751')


def context():return Context(prec=110,rounding=ROUND_HALF_EVEN,Emin=-999999,Emax=999999)
def dec(f):return D(f.numerator)/D(f.denominator)
def derivative(p):return [i*p[i] for i in range(1,len(p))] or [F(0)]


def multiply(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out


def integral(p):return sum((x/F(i+1) for i,x in enumerate(p)),F(0))


def evaluate(p,x):
    result=D(0)
    for a in reversed(p):result=result*x+a
    return result


def physical(card,rpm):
    g,m=card['geometry'],card['material']
    L,t,r0=(F(g[k]) for k in ('span_m','thickness_m','root_radius_m'))
    E,rho=F(m['youngs_modulus_Pa']),F(m['density_kg_m3'])
    omega=F(rpm)*2*PI/60
    return r0/L,12*rho*omega*omega*L**4/(E*t*t),E*t*t/(12*rho*L**4)


@lru_cache(maxsize=12)
def exact_matrices(order,eta):
    """s^2 times shifted Legendre polynomials; all integrations rational."""
    P=[[F(1)],[F(-1),F(2)]]
    for n in range(1,order-1):
        a=[v*(2*n+1) for v in multiply([F(-1),F(2)],P[-1])]
        for i,v in enumerate(P[-2]):a[i]-=n*v
        P.append([v/(n+1) for v in a])
    basis=[[F(0),F(0),*p] for p in P[:order]]
    first=[derivative(p) for p in basis];second=[derivative(p) for p in first]
    q=[eta+F(1,2),-eta,F(-1,2)]
    bending=[[F(0)]*order for _ in range(order)];geometric=[[F(0)]*order for _ in range(order)];mass=[[F(0)]*order for _ in range(order)]
    for i in range(order):
        for j in range(i+1):
            bending[i][j]=bending[j][i]=integral(multiply(second[i],second[j]))
            geometric[i][j]=geometric[j][i]=integral(multiply(q,multiply(first[i],first[j])))
            mass[i][j]=mass[j][i]=integral(multiply(basis[i],basis[j]))
    return basis,bending,geometric,mass


def cholesky(A):
    n=len(A);L=[[D(0)]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            x=A[i][j]-sum((L[i][k]*L[j][k] for k in range(j)),D(0))
            if i==j:
                if x<=0:raise ArithmeticError('polynomial mass is not positive')
                L[i][j]=x.sqrt()
            else:L[i][j]=x/L[j][j]
    return L


def forward(L,b):
    out=[]
    for i,v in enumerate(b):out.append((v-sum((L[i][j]*out[j] for j in range(i)),D(0)))/L[i][i])
    return out


def jacobi(A):
    n=len(A);A=[row[:] for row in A];V=[[D(int(i==j)) for j in range(n)] for i in range(n)]
    scale=max(D(1),max(abs(A[i][i]) for i in range(n)))
    for sweep in range(60):
        if max(abs(A[i][j]) for i in range(n) for j in range(i))<=D('1e-65')*scale:
            return [A[i][i] for i in range(n)],V,sweep
        for p in range(n-1):
            for q in range(p+1,n):
                a=A[p][q]
                if abs(a)<=D('1e-70')*scale:continue
                tau=(A[q][q]-A[p][p])/(2*a)
                t=(D(1) if tau>=0 else D(-1))/(abs(tau)+(1+tau*tau).sqrt())
                c=1/(1+t*t).sqrt();s=t*c
                A[p][p]-=t*a;A[q][q]+=t*a;A[p][q]=A[q][p]=D(0)
                for k in range(n):
                    if k not in (p,q):
                        ap,aq=A[k][p],A[k][q]
                        A[k][p]=A[p][k]=c*ap-s*aq;A[k][q]=A[q][k]=s*ap+c*aq
                    vp,vq=V[k][p],V[k][q];V[k][p]=c*vp-s*vq;V[k][q]=s*vp+c*vq
    raise ArithmeticError('Jacobi sweep budget exhausted')


def solve(eta,kappa,order):
    with localcontext(context()):
        eta,kappa=F(eta),F(kappa)
        if type(order) is not int or not 4<=order<=24 or eta<0 or kappa<0:raise ValueError('bounded positive polynomial basis required')
        basis,kb,kg,mass=exact_matrices(order,eta)
        M=[[dec(v) for v in row] for row in mass]
        K=[[dec(kb[i][j]+kappa*kg[i][j]) for j in range(order)] for i in range(order)]
        L=cholesky(M)
        columns=[forward(L,[K[i][j] for i in range(order)]) for j in range(order)]
        X=[[columns[j][i] for j in range(order)] for i in range(order)]
        A=[forward(L,row) for row in X]
        skew=max(abs(A[i][j]-A[j][i]) for i in range(order) for j in range(i))
        if skew>D('1e-60')*max(D(1),max(abs(A[i][i]) for i in range(order))):raise ArithmeticError('mass transform skew gate failed')
        for i in range(order):
            for j in range(i):A[i][j]=A[j][i]=(A[i][j]+A[j][i])/2
        eigen,Q,sweeps=jacobi(A);indices=sorted(range(order),key=lambda i:eigen[i])
        if eigen[indices[0]]<=0:raise ArithmeticError('nonpositive polynomial spectrum')
        modes=[]
        for rank,index in enumerate(indices[:3],1):
            a=[D(0)]*order
            for i in reversed(range(order)):
                a[i]=(Q[i][index]-sum((L[j][i]*a[j] for j in range(i+1,order)),D(0)))/L[i][i]
            norm=sum((a[i]*M[i][j]*a[j] for i in range(order) for j in range(order)),D(0)).sqrt();a=[v/norm for v in a]
            phi=[D(0)]*(order+2)
            for i,p in enumerate(basis):
                for j,c in enumerate(p):phi[j]+=a[i]*dec(c)
            if evaluate(phi,D(1))<0:a=[-x for x in a];phi=[-x for x in phi]
            residual=max(abs(sum((K[i][j]*a[j] for j in range(order)),D(0))-eigen[index]*sum((M[i][j]*a[j] for j in range(order)),D(0))) for i in range(order))
            scale=max(D(1),max(abs(sum((K[i][j]*a[j] for j in range(order)),D(0))) for i in range(order)))
            if residual/scale>D('1e-45'):raise ArithmeticError('polynomial generalized residual gate failed')
            modes.append({'rank':rank,'lambda':eigen[index],'coefficients':a,'polynomial':phi,
                          'quarter_span_shape':[evaluate(phi,D(i)/4) for i in range(5)],'absolute_matrix_residual':residual})
        return {'order':order,'all_eigenvalues':[eigen[i] for i in indices],'modes':modes,'jacobi_sweeps':sweeps,'mass_transform_skew':skew}


def zero_spin_roots():
    with localcontext(context()):
        def cosine(x):
            out,term=D(1),D(1)
            for n in range(1,130):
                term*=-x*x/((2*n-1)*(2*n));out+=term
                if abs(term)<D('1e-100'):return out
            raise ArithmeticError('cosine budget exhausted')
        def f(x):return cosine(x)*(x.exp()+(-x).exp())/2+1
        result=[]
        for a,b in (('1.8','1.9'),('4.6','4.8'),('7.8','7.9')):
            lo,hi=D(a),D(b);flo=f(lo)
            for _ in range(180):
                mid=(lo+hi)/2;fm=f(mid)
                if flo*fm>0:lo=mid;flo=fm
                else:hi=mid
            result.append(((lo+hi)/2)**4)
        return result
