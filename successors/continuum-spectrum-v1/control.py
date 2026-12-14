"""Independent flux shooting on a point background;no interval proof claims."""
import math
from upstream import feedback_control

class Field:
    def __init__(self,par,pitch,mode,source):
        mid=lambda x:(float(x.lo)+float(x.hi))/2
        self.chi=mid(par['chi']);self.gamma=self.chi*mid(par['kappa']) if mode=='feedback' else 0.0
        profile=source['pitch_profile'];w=source['extension_profile'] if mode=='feedback' else ['0']*len(profile)
        constant=par['eta'].hi==0 or pitch in ('0','1/2')
        self.field=feedback_control.GaussField(w,profile,mid(par['kappa']),mid(par['eta']),self.chi,float(par['d']),mid(par['cubic']),float(par['root']),constant)
    def state(self,s):return self.field.state(s)

def root(field,cells,anchor):
    samples=[field.state(j/(2*cells)) for j in range(2*cells+1)]
    def determinant(lam):
        y=[0.0,0.0,1.0,0.0,0.0,0.0,0.0,1.0];step=1/cells
        def rate(z,coeff):
            h,k,V=coeff;out=[]
            for offset in (0,4):
                v,u,p,q=z[offset:offset+4];du=(q-h*p)/k;dv=p/field.chi-h*du
                out.extend([dv,du,(-field.gamma-lam)*v,(V-lam)*u])
            return out
        for j in range(cells):
            k1=rate(y,samples[2*j]);k2=rate([a+step*v/2 for a,v in zip(y,k1)],samples[2*j+1])
            k3=rate([a+step*v/2 for a,v in zip(y,k2)],samples[2*j+1]);k4=rate([a+step*v for a,v in zip(y,k3)],samples[2*j+2])
            y=[math.fsum([a,step*(v+2*w+2*x+z)/6]) for a,v,w,x,z in zip(y,k1,k2,k3,k4)]
        return y[2]*y[7]-y[6]*y[3]
    radius=.002*max(1,abs(anchor));lo,hi=anchor-radius,anchor+radius;fl,fh=determinant(lo),determinant(hi)
    if fl*fh>=0:raise ArithmeticError('registered shooting bracket has no sign change')
    for _ in range(44):
        mid=(lo+hi)/2;fm=determinant(mid)
        if fl*fm<=0:hi=mid;fh=fm
        else:lo=mid;fl=fm
    return {'cells':cells,'lambda_numerical':format((lo+hi)/2,'.17g'),'terminal_determinant':format(determinant((lo+hi)/2),'.17g'),'bracket_endpoint_signs':[-1 if fl<0 else 1,-1 if fh<0 else 1]}

