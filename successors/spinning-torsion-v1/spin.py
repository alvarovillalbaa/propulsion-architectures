"""Numerical Picard equilibrium and RK4 shooting for an isolated torsion model."""
import math


def kernel(values):
    n = len(values)-1
    if n < 2:
        raise ValueError('at least two cells required')
    h=1/n;area=[0.0];moment=[0.0]
    for j,(a,b) in enumerate(zip(values,values[1:])):
        area.append(area[-1]+h*(a+b)/2)
        moment.append(moment[-1]+j*h*h*(a+b)/2+h*h*(a/6+b/3))
    return [moment[i]+i*h*(area[-1]-area[i]) for i in range(n+1)]


def equilibrium(eta,beta,n,tolerance=2e-15,iterations=200):
    if not 0 <= eta < 2 or not 0 <= beta <= math.pi/2 or type(n) is not int or n<2:
        raise ValueError('registered contraction/angle/mesh domain required')
    if eta == 0 or beta == 0 or beta == math.pi/2:
        return dict(profile=[format(beta,'.17g')]*(n+1),iterations=0,last_update_rad='0')
    values=[beta]*(n+1)
    for step in range(iterations):
        out=[beta-eta*q/2 for q in kernel([math.sin(2*v) for v in values])]
        error=max(abs(a-b) for a,b in zip(out,values));values=out
        if error<tolerance:
            return dict(profile=[format(v,'.17g') for v in values],iterations=step+1,last_update_rad=format(error,'.17g'))
    raise ArithmeticError('Picard iteration cap reached')


def interpolate(values,s):
    n=len(values)-1
    j=min(int(s*n),n-1);f=s*n-j
    return values[j]*(1-f)+values[j+1]*f


def eigenvalue(eta,beta,profile,steps=1024):
    if eta==0 or beta==0 or beta==math.pi/2:
        return math.pi**2/4+eta*(1 if beta==0 else -1 if beta==math.pi/2 else 0)
    values=list(map(float,profile));h=1/steps
    def endpoint(lam):
        u,v=0.0,1.0
        for j in range(steps):
            s=j*h
            a=eta*math.cos(2*interpolate(values,s))-lam
            b=eta*math.cos(2*interpolate(values,s+h/2))-lam
            c=eta*math.cos(2*interpolate(values,s+h))-lam
            ku1,kv1=v,a*u
            ku2,kv2=v+h*kv1/2,b*(u+h*ku1/2)
            ku3,kv3=v+h*kv2/2,b*(u+h*ku2/2)
            ku4,kv4=v+h*kv3,c*(u+h*ku3)
            u+=h*(ku1+2*ku2+2*ku3+ku4)/6
            v+=h*(kv1+2*kv2+2*kv3+kv4)/6
        return v
    lo,hi=math.pi**2/4-eta-1e-10,math.pi**2/4+eta+1e-10
    if endpoint(lo)<0 or endpoint(hi)>0:
        raise ArithmeticError('fundamental shooting bracket not admitted')
    for _ in range(48):
        mid=(lo+hi)/2
        if endpoint(mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2


def solve(eta,beta,n,scale,steps):
    state=equilibrium(eta,beta,n);lam=eigenvalue(eta,beta,state['profile'],steps)
    return dict(elements=n,**state,lambda_numerical=format(lam,'.17g'),frequency_Hz_numerical=format(math.sqrt(scale*lam)/(2*math.pi),'.17g'))
