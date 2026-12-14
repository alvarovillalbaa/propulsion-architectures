"""Independent bracketed-cubic RK4 shooting and unexpanded Gauss tangent."""
import math

def inverse(a,b,flux):
    if a<=0 or b<0:raise ValueError('positive constitutive tangent required')
    lo,hi=sorted([0.0,flux/a])
    for _ in range(54):
        q=(lo+hi)/2
        if a*q+b*q*q*q>flux:hi=q
        else:lo=q
    return (lo+hi)/2

def rod(kappa,root,s):
    if kappa==0:return 0.0,0.0
    k=math.sqrt(kappa);B=(1+root*k*math.sin(k))/(k*math.cos(k))
    return root*math.cos(k*s)+B*math.sin(k*s)-root-s,-root*k*math.sin(k*s)+B*k*math.cos(k*s)-1

def shoot(kappa,eta,chi,d,b,root,beta,cells,constant=False):
    if constant:
        rows=[]
        for j in range(cells+1):
            w,n=rod(kappa,root,j/cells);rows.append([w,n,beta,0.0])
        return rows
    def rate(s,y):
        w,n,t,flux=y;q=inverse(1+chi*n,b,flux)
        return [n-d*q*q/2,-kappa*(root+s+w),q,eta*math.sin(2*t)/2]
    def integrate(n0,flux0):
        y=[0.0,n0,beta,flux0];rows=[y[:]];h=1/cells
        for j in range(cells):
            s=j*h;k1=rate(s,y);k2=rate(s+h/2,[a+h*v/2 for a,v in zip(y,k1)])
            k3=rate(s+h/2,[a+h*v/2 for a,v in zip(y,k2)]);k4=rate(s+h,[a+h*v for a,v in zip(y,k3)])
            y=[math.fsum([a,h*(v+2*w+2*x+z)/6]) for a,v,w,x,z in zip(y,k1,k2,k3,k4)];rows.append(y[:])
        return rows
    n0=kappa*(root+.5);flux0=-eta*math.sin(2*beta)/2
    for _ in range(12):
        rows=integrate(n0,flux0);f,g=rows[-1][1],rows[-1][3]
        if max(abs(f),abs(g))<1e-12:return rows
        eps=1e-7;nrows=integrate(n0+eps,flux0);prows=integrate(n0,flux0+eps)
        a,c=(nrows[-1][1]-f)/eps,(nrows[-1][3]-g)/eps
        b0,d0=(prows[-1][1]-f)/eps,(prows[-1][3]-g)/eps;det=a*d0-b0*c
        if abs(det)<1e-10:raise ArithmeticError('shooting Jacobian singular')
        n0-=(d0*f-b0*g)/det;flux0-=(-c*f+a*g)/det
    raise ArithmeticError('independent shooting cap')

class GaussField:
    def __init__(self,w,t,kappa,eta,chi,d,b,root,constant):
        self.w,self.t=list(map(float,w)),list(map(float,t));self.n=len(w)-1
        self.kappa,self.eta,self.chi,self.d,self.b,self.root=kappa,eta,chi,d,b,root;self.constant=constant
        self.tw=[0.0]*(self.n+1);self.tt=[0.0]*(self.n+1)
        for j in range(self.n-1,-1,-1):
            self.tw[j]=math.fsum([self.tw[j+1],(self.w[j]+self.w[j+1])/(2*self.n)])
            self.tt[j]=math.fsum([self.tt[j+1],self.integral(self.t[j],self.t[j+1],1/self.n)]) if not constant else 0.0
    @staticmethod
    def integral(a,b,length):
        mid=(a+b)/2;shift=(b-a)/(2*math.sqrt(3))
        return length*(math.sin(2*(mid-shift))+math.sin(2*(mid+shift)))/2
    def state(self,s):
        j=min(int(s*self.n),self.n-1);z=s*self.n-j;w=self.w[j]*(1-z)+self.w[j+1]*z;t=self.t[j]*(1-z)+self.t[j+1]*z;length=(j+1)/self.n-s
        n=self.kappa*(self.root*(1-s)+(1-s*s)/2+self.tw[j+1]+(w+self.w[j+1])*length/2)
        flux=0.0 if self.constant else -self.eta*(self.tt[j+1]+self.integral(t,self.t[j+1],length))/2
        q=inverse(1+self.chi*n,self.b,flux)
        return math.sqrt(self.d)*q,1+self.chi*n+3*self.b*q*q,self.eta*math.cos(2*t)

def matrix(field,order,cells):
    samples=[];shift=1/(2*math.sqrt(3));chi=field.chi;gamma=chi*field.kappa
    for cell in range(cells):
        for sign in [-1,1]:
            s=(cell+.5+sign*shift)/cells;h,k,V=field.state(s)
            freq=[(2*j+1)*math.pi/2 for j in range(order)]
            u=[math.sqrt(2)*math.sin(f*s) for f in freq];du=[math.sqrt(2)*f*math.cos(f*s) for f in freq]
            samples.append((k,V,du+[h*v for v in du],[0.0]*order+du,[0.0]*order+u,u+[0.0]*order))
    n=2*order;K=[[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i,n):
            K[i][j]=K[j][i]=math.fsum((chi*a[i]*a[j]+k*b[i]*b[j]+V*c[i]*c[j]-gamma*v[i]*v[j])/(2*cells) for k,V,a,b,c,v in samples)
    return K

