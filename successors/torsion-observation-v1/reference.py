"""Directed Prandtl Fourier sums and independent rational inverse algebra."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import observe


def section(card,order):
    if type(order) is not int or not 2<=order<=256:raise ValueError('bounded Fourier order required')
    c,t,L,Ip=observe.geometry(card);pl,pu=map(F,observe.pi_certificate()['pi_outer_exact'])
    ratio=c*c/(t*t);num,den=ratio.numerator,ratio.denominator
    sums=[]
    for up in [False,True]:
        with localcontext(observe.context(observe.ROUND_CEILING if up else observe.ROUND_FLOOR)):
            total=D(0)
            for i in range(order):
                m=2*i+1
                for j in range(order):
                    n=2*j+1
                    total+=D(den)/D(m*m*n*n*(den*m*m+num*n*n))
            sums.append(F(total))
    n0=2*order+1;tail=F(1,n0**4)+F(1,6*n0**3)
    remainder=2*tail*(1+1/ratio)
    coefficient_lower=256*c**3*t/pu**6;coefficient_upper=256*c**3*t/pl**6
    lo=observe.outward(coefficient_lower*sums[0]);hi=observe.outward(coefficient_upper*(sums[1]+remainder),True)
    return {'order':order,'positive_Fourier_terms':order*order,'J_lower_exact':str(F(lo)),
            'J_upper_exact':str(F(hi)),'positive_tail_upper_exact':str(remainder),
            'definition':'-Laplacian(psi)=2,psi=0 on rectangular boundary;J=2integral(psi).Positive odd-odd Fourier expansion.'}


def inverse(matrix):
    n=len(matrix);a=[list(map(F,row))+[F(int(i==j)) for j in range(n)] for i,row in enumerate(matrix)]
    for col in range(n):
        pivot=next(i for i in range(col,n) if a[i][col])
        a[col],a[pivot]=a[pivot],a[col];value=a[col][col];a[col]=[v/value for v in a[col]]
        for i in range(n):
            if i!=col:
                value=a[i][col];a[i]=[v-value*w for v,w in zip(a[i],a[col])]
    return [row[n:] for row in a]


def condition(matrix):
    with localcontext(observe.parent.e.r.spectral.context()):
        J=[list(map(F,row)) for row in matrix]
        A=[[observe.dec(sum(J[k][i]*J[k][j] for k in range(3))) for j in range(3)] for i in range(3)]
        trace=sum(A[i][i] for i in range(3))
        second=sum(A[i][i]*A[j][j]-A[i][j]*A[j][i] for i,j in [(0,1),(0,2),(1,2)])
        determinant=A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1])-A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])+A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0])
        def poly(x):return ((x-trace)*x+second)*x-determinant
        disc=(trace*trace-3*second).sqrt();upper=max(sum(map(abs,row)) for row in A)+1
        cuts=[D(0),(trace-disc)/3,(trace+disc)/3,upper];roots=[]
        for lo,hi in zip(cuts,cuts[1:]):
            fl=poly(lo)
            if fl*poly(hi)>=0:raise ArithmeticError('Gram spectrum not separated')
            for _ in range(400):
                mid=(lo+hi)/2;value=poly(mid)
                if fl*value>0:lo,fl=mid,value
                else:hi=mid
                if hi-lo<D('1e-80'):break
            else:raise ArithmeticError('Gram root isolation exhausted')
            roots.append((lo+hi)/2)
        return {'Gram_eigenvalues':roots,'condition_number':(roots[-1]/roots[0]).sqrt()}
