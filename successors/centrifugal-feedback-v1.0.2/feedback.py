"""Displaced-radius static fixed point and two-field tangent matrices."""
import math
from upstream import solver,axial_dynamics as ad

def text(x):return format(x,'.17g')
def interp(p,s):
    n=len(p)-1;j=min(int(s*n),n-1);t=s*n-j
    return p[j]*(1-t)+p[j+1]*t

class Field:
    def __init__(self,w,theta,kappa,eta,chi,d,b,root,constant=False):
        self.w,self.theta=list(map(float,w)),list(map(float,theta));self.n=len(w)-1
        if len(theta)!=len(w) or self.n<2:raise ValueError('paired nonempty profiles required')
        self.kappa,self.eta,self.chi,self.d,self.b,self.root=kappa,eta,chi,d,b,root
        self.constant=constant;self.sine=[0.0]*(self.n+1);self.extension=[0.0]*(self.n+1)
        for j in range(self.n-1,-1,-1):
            self.extension[j]=math.fsum([self.extension[j+1],(self.w[j]+self.w[j+1])/(2*self.n)])
            self.sine[j]=math.fsum([self.sine[j+1],solver.sine_integral(self.theta[j],self.theta[j+1],1/self.n)]) if not constant else 0.0
    def state(self,s):
        j=min(int(s*self.n),self.n-1);length=(j+1)/self.n-s;w=interp(self.w,s);theta=interp(self.theta,s)
        tail=self.extension[j+1]+(w+self.w[j+1])*length/2
        n=self.kappa*(self.root*(1-s)+(1-s*s)/2+tail)
        flux=0.0 if self.constant else -self.eta*(self.sine[j+1]+solver.sine_integral(theta,self.theta[j+1],length))/2
        q=solver.inverse(1+self.chi*n,self.b,flux)
        return w,theta,n,q

def solve(kappa,eta,chi,d,b,root,beta,cells,iterations,tolerance,constant=False):
    w=[0.0]*(cells+1);theta=[beta]*(cells+1)
    for it in range(iterations):
        field=Field(w,theta,kappa,eta,chi,d,b,root,constant)
        rates=[(n-d*q*q/2,q) for _,_,n,q in (field.state(i/cells) for i in range(cells+1))]
        nw=[0.0];nt=[beta]
        for i in range(cells):
            nw.append(math.fsum([nw[-1],(rates[i][0]+rates[i+1][0])/(2*cells)]))
            nt.append(math.fsum([nt[-1],(rates[i][1]+rates[i+1][1])/(2*cells)]))
        change=max(max(abs(x-y) for x,y in zip(w,nw)),max(abs(x-y) for x,y in zip(theta,nt)))
        w,theta=nw,nt
        if change<=tolerance:return {'cells':cells,'iterations':it+1,'last_change':text(change),'extension_profile':[text(x) for x in w],'pitch_profile':[text(x) for x in theta]}
    raise ArithmeticError('static iteration cap;do not relax protocol')

def coefficients(field):
    class Tangent:
        chi=field.chi
        def state(self,s):
            w,t,n,q=field.state(s);h=math.sqrt(field.d)*q;k=1+field.chi*n+3*field.b*q*q
            return field.chi,field.chi*h,k+field.chi*h*h,field.eta*math.cos(2*t),k
    return Tangent()

def matrix(field,order,cells):
    full,_=ad.assemble(coefficients(field),order,cells)
    # Variation of -rho*A*Omega²*(r+x+u)²/2;orthonormal axial mass.
    for i in range(order):full[i][i]-=field.chi*field.kappa
    return full

def subspace(full,order,maximum):
    ids=list(range(order))+list(range(maximum,maximum+order))
    return [[full[i][j] for j in ids] for i in ids]

def spectra(full,order):
    roots=[]
    for value,vec in ad.jacobi(full)[:4]:
        residual=math.sqrt(math.fsum((math.fsum(a*b for a,b in zip(row,vec))-value*x)**2 for row,x in zip(full,vec)))
        roots.append({'lambda_numerical':text(value),'vector':[text(x) for x in vec],'axial_mass_fraction_numerical':text(math.fsum(x*x for x in vec[:order])),'matrix_residual_norm':text(residual)})
    massless=ad.jacobi(ad.schur(full,order))[0][0]
    return {'order_per_field':order,'matrix':ad.encode(full),'coupled_roots':roots,'massless_finite_Schur_lambda1_numerical':text(massless)}

