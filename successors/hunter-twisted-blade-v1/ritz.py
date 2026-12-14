"""Independent global Ritz space with dense mass normalization."""

from decimal import Decimal as D, localcontext
from functools import cache
from math import cos, fsum, pi, sin, sqrt

from spectral import cholesky, context, forward, jacobi


def legendre(x, degree):
    p = [1., x]
    for j in range(1, degree):
        p.append(((2*j+1)*x*p[j]-j*p[j-1])/(j+1))
    return p


@cache
def quadrature():
    order = 24
    result = []
    for j in range(1, order//2+1):
        x = cos(pi*(j-0.25)/(order+0.5))
        for _ in range(12):
            p = legendre(x, order)
            dx = p[-1]*(1-x*x)/(order*(p[-2]-x*p[-1]))
            x -= dx
            if abs(dx) <= 1e-15:
                break
        else:
            raise ArithmeticError("Gauss root did not converge")
        pp = legendre(x, order)
        derivative = order*(pp[-2]-x*pp[-1])/(1-x*x)
        w = 1/((1-x*x)*derivative**2)
        result.extend((((1-x)/2,w),((1+x)/2,w)))
    return sorted(result)


def curvature_basis(t, span, order):
    p = legendre(2*t-1, order+1)
    slopes = [t]+[(p[j+1]-p[j-1])/(4*j+2) for j in range(1,order+1)]
    values = [t*t/2]+[(slopes[j+1]-slopes[j-1])/(4*j+2) for j in range(1,order)]
    return values, [x/span for x in slopes[:order]], [x/span**2 for x in p[:order]]


def span_load(r0, r1, m0, m1):
    return (r1-r0)*(r0*m0 + (r0+r1)*(m0+m1) + r1*m1)/6


@cache
def ritz_matrix(data, root, spacing, pitch, order):
    span = spacing*(len(data)-1)
    radius = [root+i*spacing for i in range(len(data))]
    patches = []
    for i, (left,right) in enumerate(zip(data,data[1:])):
        rest = fsum(span_load(radius[j],radius[j+1],data[j][0],data[j+1][0]) for j in range(i+1,len(data)-1))
        for k,w in quadrature():
            mu, weak, strong, theta = [(1-k)*a+k*b for a,b in zip(left,right)]
            m = spacing*w*mu
            angle = (theta+pitch)*pi/180
            weak_direction = (-sin(angle), cos(angle))
            strong_direction = (cos(angle), sin(angle))
            stiffness = [[weak*u*v+strong*a*b for v,b in zip(weak_direction,strong_direction)]
                         for u,a in zip(weak_direction,strong_direction)]
            v,d,dd = curvature_basis((i+k)/(len(data)-1),span,order)
            tension = rest + span_load(radius[i]+k*spacing, radius[i+1], mu, right[0])
            patches.append((m,spacing*w*stiffness[0][0],spacing*w*stiffness[0][1],spacing*w*stiffness[1][1],
                            spacing*w*tension,v,d,dd))
    with localcontext(context()):
        m = [[D(fsum(mm*v[i]*v[j] for mm,_,_,_,_,v,_,_ in patches)) for j in range(order)] for i in range(order)]
        g = [[D(fsum(f*d[i]*d[j] for _,_,_,_,f,_,d,_ in patches)) for j in range(order)] for i in range(order)]
        terms = [(0,0,1),(0,1,2),(1,1,3)]
        b = [[[D(fsum(row[index]*row[-1][i]*row[-1][j] for row in patches)) for j in range(order)]
               for i in range(order)] for _,_,index in terms]
        factor = cholesky(m)
        return m,g,b,factor


def reference(matrix, rpm, rotating_frame):
    m,g,b,l = matrix
    n = len(m)
    with localcontext(context()):
        spin2 = D((rpm*pi/30)**2)
        blocks = []
        for index, bend in enumerate(b):
            k = [[bend[i][j] for j in range(n)] for i in range(n)]
            if index != 1:
                for i in range(n):
                    for j in range(n):
                        k[i][j] += spin2*(g[i][j]-(m[i][j] if index == 0 and rotating_frame else 0))
            columns = [forward(l,[k[i][j] for i in range(n)]) for j in range(n)]
            blocks.append([forward(l,[col[i] for col in columns]) for i in range(n)])
        a,c,d = blocks
        transformed = [a[i]+c[i] for i in range(n)]+[[r[i] for r in c]+d[i] for i in range(n)]
        for i in range(2*n):
            for j in range(i):
                q = (transformed[i][j]+transformed[j][i])/2
                transformed[i][j] = transformed[j][i] = q
        eigenvalues,_,_ = jacobi(transformed)
        return [sqrt(float(v))/(2*pi) for v in sorted(eigenvalues)[:2]]
