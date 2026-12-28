"""Numerical equilibrium, spectral shooting and a three-sine trial vector."""
import math


def inverse(a,b,q):
    if not a>0 or b<0:raise ValueError('positive monotone constitutive law required')
    z=q/a
    for _ in range(9):z-=(a*z+b*z*z*z-q)/(a+3*b*z*z)
    return z


def rigidity(s,eta,ratio,root):
    return 1+eta*ratio*((root+1)**2-(root+s)**2)/2


def interp(profile,s):
    n=len(profile)-1;j=min(int(s*n),n-1);f=s*n-j
    return profile[j]*(1-f)+profile[j+1]*f


def sine_integral(a,b,length):
    d=b-a;sinc=math.sin(d)/d if d else 1.0
    return length*math.sin(a+b)*sinc


class Field:
    def __init__(self,profile,eta,ratio,root,cubic):
        self.p=list(map(float,profile));self.n=len(profile)-1
        self.eta,self.ratio,self.root,self.b=eta,ratio,root,cubic
        self.tail=[0.0]*(self.n+1)
        for j in range(self.n-1,-1,-1):self.tail[j]=self.tail[j+1]+sine_integral(self.p[j],self.p[j+1],1/self.n)

    def state(self,s):
        j=min(int(s*self.n),self.n-1);theta=interp(self.p,s)
        tail=self.tail[j+1]+sine_integral(theta,self.p[j+1],(j+1)/self.n-s)
        flux=-self.eta*tail/2;a=rigidity(s,self.eta,self.ratio,self.root)
        z=inverse(a,self.b,flux)
        return a+3*self.b*z*z,self.eta*math.cos(2*theta)


def equilibrium(eta,beta,ratio,root,cubic,n):
    if not 0<=eta<2 or not 0<=beta<=math.pi/2 or ratio<1 or root<0 or cubic<0 or n<2:
        raise ValueError('registered monotone contraction domain required')
    if eta==0 or beta in (0,math.pi/2):return {'profile':[format(beta,'.17g')]*(n+1),'iterations':0,'last_update_rad':'0'}
    values=[beta]*(n+1);h=1/n
    for iteration in range(200):
        sine=[math.sin(2*v) for v in values];tail=[0.0]*(n+1)
        for j in range(n-1,-1,-1):tail[j]=tail[j+1]+h*(sine[j]+sine[j+1])/2
        slopes=[inverse(rigidity(j*h,eta,ratio,root),cubic,-eta*tail[j]/2) for j in range(n+1)]
        out=[beta]
        for a,b in zip(slopes,slopes[1:]):out.append(out[-1]+h*(a+b)/2)
        error=max(abs(a-b) for a,b in zip(out,values));values=out
        if error<2e-15:return {'profile':[format(v,'.17g') for v in values],'iterations':iteration+1,'last_update_rad':format(error,'.17g')}
    raise ArithmeticError('Picard iteration cap reached')


def spectrum(field,steps):
    eta=field.eta
    if eta==0:return math.pi**2/4,['1','0','0']
    coefficients=[field.state(j/(2*steps)) for j in range(2*steps+1)];h=1/steps
    def integrate(lam,save=False):
        u,v=0.0,1.0;profile=[u]
        for j in range(steps):
            (a,q),(b,r),(c,s)=coefficients[2*j:2*j+3]
            u1,v1=v/a,(q-lam)*u
            u2,v2=(v+h*v1/2)/b,(r-lam)*(u+h*u1/2)
            u3,v3=(v+h*v2/2)/b,(r-lam)*(u+h*u2/2)
            u4,v4=(v+h*v3)/c,(s-lam)*(u+h*u3)
            u+=h*(u1+2*u2+2*u3+u4)/6;v+=h*(v1+2*v2+2*v3+v4)/6
            if save:profile.append(u)
        return v,profile
    kmax=max(k for k,q in coefficients)
    lo,hi=math.pi**2/4-eta-1e-10,kmax*math.pi**2/4+eta+1e-10
    if integrate(lo)[0]<0 or integrate(hi)[0]>0:raise ArithmeticError('first spectral bracket not admitted')
    for _ in range(48):
        mid=(lo+hi)/2
        if integrate(mid)[0]>0:lo=mid
        else:hi=mid
    lam=(lo+hi)/2;v,profile=integrate(lam,True);projection=[]
    for mode in range(3):
        k=(2*mode+1)*math.pi/2
        terms=[u*math.sin(k*j/steps)*(1 if j in (0,steps) else 4 if j%2 else 2) for j,u in enumerate(profile)]
        projection.append(2*h*math.fsum(terms)/3)
    if not projection[0]>0:raise ArithmeticError('nonzero fundamental projection required')
    trial=['1']+[format(v/projection[0],'.17g') for v in projection[1:]]
    return lam,trial


def solve(eta,beta,ratio,root,cubic,n,scale,steps):
    state=equilibrium(eta,beta,ratio,root,cubic,n)
    lam,trial=spectrum(Field(state['profile'],eta,ratio,root,cubic),steps)
    return dict(elements=n,**state,lambda_numerical=format(lam,'.17g'),
                frequency_Hz_numerical=format(math.sqrt(scale*lam)/(2*math.pi),'.17g'),trial_sine_coefficients=trial)


def independent_tip(eta,beta,ratio,root,cubic,steps):
    if eta==0 or beta in (0,math.pi/2):return beta
    h=1/steps
    def run(flux):
        angle=beta
        def f(s,a,m):return inverse(rigidity(s,eta,ratio,root),cubic,m),eta*math.sin(2*a)/2
        for j in range(steps):
            s=j*h;a1,m1=f(s,angle,flux);a2,m2=f(s+h/2,angle+h*a1/2,flux+h*m1/2)
            a3,m3=f(s+h/2,angle+h*a2/2,flux+h*m2/2);a4,m4=f(s+h,angle+h*a3,flux+h*m3)
            angle+=h*(a1+2*a2+2*a3+a4)/6;flux+=h*(m1+2*m2+2*m3+m4)/6
        return angle,flux
    lo,hi=-eta/2,0.0
    if run(lo)[1]>0 or run(hi)[1]<0:raise ArithmeticError('static shooting bracket not admitted')
    for _ in range(44):
        mid=(lo+hi)/2
        if run(mid)[1]>0:hi=mid
        else:lo=mid
    return run((lo+hi)/2)[0]
