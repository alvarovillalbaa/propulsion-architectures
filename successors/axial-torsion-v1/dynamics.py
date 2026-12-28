"""Nested sine Galerkin matrices and paired finite-inertia/massless spectra."""
import math
from upstream import solver


def jacobi(matrix):
    n=len(matrix)
    if not n or any(len(row)!=n for row in matrix):raise ValueError('square matrix required')
    a=[row[:] for row in matrix];v=[[float(i==j) for j in range(n)] for i in range(n)]
    for _ in range(80*n*n):
        p,q=max(((i,j) for i in range(n) for j in range(i+1,n)),key=lambda ij:abs(a[ij[0]][ij[1]])) if n>1 else (0,0)
        scale=max(1.0,max(abs(a[i][i]) for i in range(n)))
        if n==1 or abs(a[p][q])<=1e-14*scale:break
        apq=a[p][q];tau=(a[q][q]-a[p][p])/(2*apq)
        t=(1 if tau>=0 else -1)/(abs(tau)+math.sqrt(1+tau*tau));c=1/math.sqrt(1+t*t);s=t*c
        a[p][p]-=t*apq;a[q][q]+=t*apq;a[p][q]=a[q][p]=0.0
        for k in range(n):
            if k not in (p,q):
                x,y=a[k][p],a[k][q];a[k][p]=a[p][k]=c*x-s*y;a[k][q]=a[q][k]=s*x+c*y
            x,y=v[k][p],v[k][q];v[k][p]=c*x-s*y;v[k][q]=s*x+c*y
    else:raise ArithmeticError('Jacobi rotation cap reached')
    order=sorted(range(n),key=lambda i:a[i][i]);out=[]
    for j in order:
        vec=[v[i][j] for i in range(n)];norm=math.sqrt(math.fsum(x*x for x in vec));vec=[x/norm for x in vec]
        index=max(range(n),key=lambda i:abs(vec[i]))
        if vec[index]<0:vec=[-x for x in vec]
        out.append((a[j][j],vec))
    return out


class Coefficients:
    def __init__(self,profile,eta,ratio,root,cubic,chi,d):
        self.field=solver.Field(profile,eta,ratio,root,cubic)
        self.chi,self.d=chi,d

    def state(self,s):
        f=self.field;j=min(int(s*f.n),f.n-1);theta=solver.interp(f.p,s)
        tail=f.tail[j+1]+solver.sine_integral(theta,f.p[j+1],(j+1)/f.n-s)
        a=solver.rigidity(s,f.eta,f.ratio,f.root);z=solver.inverse(a,f.b,-f.eta*tail/2)
        # At the exact constant-angle equilibria, the true derivative is zero.
        if f.eta==0 or all(v==f.p[0] for v in f.p):z=0.0
        k=a+3*f.b*z*z;potential=f.eta*math.cos(2*theta)
        h=math.sqrt(self.d)*z
        return self.chi,self.chi*h,k+self.chi*h*h,potential,k


def assemble(field,order,cells,gauss=False):
    if cells<2 or cells%2 or order<2:raise ValueError('bounded even quadrature and positive order required')
    nodes=[]
    if gauss:
        shift=1/(2*math.sqrt(3))
        for j in range(cells):
            nodes.extend([((j+.5-shift)/cells,1/(2*cells)),((j+.5+shift)/cells,1/(2*cells))])
    else:
        nodes=[(j/cells,(1 if j in (0,cells) else 4 if j%2 else 2)/(3*cells)) for j in range(cells+1)]
    samples=[]
    for s,w in nodes:
        a,b,c,q,k=field.state(s);freq=[(2*j+1)*math.pi/2 for j in range(order)]
        u=[math.sin(f*s) for f in freq];du=[f*math.cos(f*s) for f in freq]
        samples.append((2*w,b,c,q,k,u,du))
    matrix=[[0.0]*(2*order) for _ in range(2*order)];reduced=[[0.0]*order for _ in range(order)]
    for i in range(order):
        matrix[i][i]=field.chi*((2*i+1)*math.pi/2)**2
        for j in range(i,order):
            cross=math.fsum(w*b*du[i]*du[j] for w,b,c,q,k,u,du in samples)
            flex=math.fsum(w*(c*du[i]*du[j]+q*u[i]*u[j]) for w,b,c,q,k,u,du in samples)
            qs=math.fsum(w*(k*du[i]*du[j]+q*u[i]*u[j]) for w,b,c,q,k,u,du in samples)
            for x,y in [(i,j),(j,i)]:
                matrix[x][order+y]=matrix[order+y][x]=cross
                matrix[order+x][order+y]=flex;reduced[x][y]=qs
    return matrix,reduced


def subspace(matrix,scalar,order,maximum):
    ids=list(range(order))+list(range(maximum,maximum+order))
    return [[matrix[i][j] for j in ids] for i in ids],[row[:order] for row in scalar[:order]]


def schur(matrix,order):
    # The uniform axial sine block is analytically diagonal.
    return [[matrix[order+i][order+j]-math.fsum(matrix[k][order+i]*matrix[k][order+j]/matrix[k][k] for k in range(order)) for j in range(order)] for i in range(order)]


def encode(matrix):return [[format(x,'.17g') for x in row] for row in matrix]


def solve(matrix,scalar,order):
    coupled=jacobi(matrix);massless=jacobi(schur(matrix,order));qs=jacobi(scalar)
    roots=[]
    for value,vec in coupled[:4]:
        axial=math.fsum(x*x for x in vec[:order]);residual=math.sqrt(math.fsum((math.fsum(a*b for a,b in zip(row,vec))-value*x)**2 for row,x in zip(matrix,vec)))
        roots.append({'lambda_numerical':format(value,'.17g'),'vector':[format(x,'.17g') for x in vec],
                      'axial_mass_fraction_numerical':format(axial,'.17g'),'matrix_residual_norm':format(residual,'.17g')})
    return {'order_per_field':order,'matrix':encode(matrix),'projected_scalar_QS_matrix':encode(scalar),
            'coupled_roots':roots,'massless_finite_Schur_lambda1_numerical':format(massless[0][0],'.17g'),
            'projected_scalar_QS_lambda1_numerical':format(qs[0][0],'.17g')}
