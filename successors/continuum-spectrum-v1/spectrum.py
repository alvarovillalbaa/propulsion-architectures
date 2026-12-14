"""Continuous vector Rayleigh/Temple enclosures around source-bound equilibria."""
from fractions import Fraction as F
from functools import lru_cache
from upstream import I,PI,reference,trig_box,feedback_bounds

def upper(x):return F(I(x).hi)
def mag(x):return I(I(x).absmax())
def power(x,n):
    out=I(1)
    for _ in range(n):out=out*x
    return out

@lru_cache(None)
def basis(j,cells,order):
    s=F(2*j+1,2*cells);angle=PI*s/2;sn=trig_box(angle);cs=trig_box(angle,True);double=trig_box(2*angle,True)
    previous_s,previous_c=-sn,cs;current_s,current_c=sn,cs;out=[]
    for n in range(order):
        out.append((current_s,current_c,PI*F(2*n+1,2)))
        following_s=2*double*current_s-previous_s;following_c=2*double*current_c-previous_c
        previous_s,current_s=current_s,following_s;previous_c,current_c=current_c,following_c
    return tuple(out)

def prepare(coefficients):
    return [(I(c),I(c)*(PI*F(2*j+1,2)),-I(c)*(PI*F(2*j+1,2)).square()) for j,c in enumerate(coefficients)]

def evaluate(prepared,values):
    return [sum((co[r]*(sn if r%2==0 else cs) for co,(sn,cs,k) in zip(prepared,values)),I(0)) for r in range(3)]

def trial(coefficients,values):return evaluate(prepare(coefficients),values)

def sums(co):return [sum((abs(c)*power(PI*F(2*j+1,2),r) for j,c in enumerate(co)),I(0)) for r in range(4)]

class Field:
    def __init__(self,par,pitch,mode,source):
        if mode not in ('reference','feedback'):raise ValueError('two declared models only')
        self.par,self.mode=par,mode;self.constant=par['eta'].hi==0 or F(pitch) in (0,F(1,2))
        self.chi=par['chi'];self.gamma=par['chi']*par['kappa'] if mode=='feedback' else I(0)
        self.angle=reference.Profile(par,pitch,source['pitch_profile']);self.pitch=F(pitch)
        self.et=F(source['pitch_error_upper']);self.ew=F(source.get('extension_error_upper','0'))
        if mode=='feedback':
            self.radial=feedback_bounds.Field(par,pitch,source['extension_profile'],source['pitch_profile']);self.nmax=I(source['root_strain_upper']);self.W=feedback_bounds.domain(par)[0]
        else:self.nmax=par['kappa']*(par['root']+F(1,2));self.W=I(0)
    def state(self,s):
        p=self.par
        if self.mode=='feedback':
            n=self.radial.tension(s)+p['kappa']*I(-self.ew,self.ew)*(1-s)
            n=I(max(F(0),F(n.lo)),min(F(self.nmax.hi),F(n.hi)))
            w=I(self.radial.point(self.radial.w,s))+I(-self.ew,self.ew);w=I(max(F(0),F(w.lo)),min(F(self.W.hi),F(w.hi)))
            np=-p['kappa']*(p['root']+s+w)
        else:
            n=p['kappa']*((p['root']+1)**2-(p['root']+s)**2)/2;np=-p['kappa']*(p['root']+s)
        if self.constant:
            q=I(0);qp=I(0);V=p['eta']*(1 if self.pitch==0 else -1 if self.pitch==F(1,2) else 0)
        else:
            theta=I(self.angle.point(s))+I(-self.et,self.et)
            flux=self.angle.flux(s)+p['eta']*I(-self.et,self.et)*(1-s)
            q=reference.constitutive_inverse(1+p['chi']*n,p['cubic'],flux)
            qp=(p['eta']*trig_box(2*theta)/2-p['chi']*np*q)/(1+p['chi']*n+3*p['cubic']*q.square())
            V=p['eta']*trig_box(2*theta,True)
        h=I(p['d']).sqrt()*q;hp=I(p['d']).sqrt()*qp
        factor=3*p['cubic']+p['chi']*p['d'];C=p['chi']*n+factor*q.square();Cp=p['chi']*np+2*factor*q*qp
        return h,hp,C,Cp,V
    def bounds(self):
        p=self.par;e=I(p['eta'].hi);chi=I(p['chi'].hi);b=I(p['cubic'].hi);Q=I(0) if self.constant else e/2
        N1=p['kappa']*(p['root']+1+self.W);N2=p['kappa']*(1+self.nmax) if self.mode=='feedback' else p['kappa']
        A1=chi*N1;A2=chi*N2
        T2=I(0) if self.constant else e/2+A1*Q
        T3=I(0) if self.constant else e*Q+A2*Q+2*A1*T2+6*b*Q*T2.square()
        d=I(p['d']).sqrt();factor=3*b+chi*p['d']
        H=[d*Q,d*T2,d*T3]
        C=[chi*self.nmax+factor*Q.square(),chi*N1+2*factor*Q*T2,chi*N2+2*factor*(T2.square()+Q*T3)]
        V=[e,2*e*Q,4*e*Q.square()+2*e*T2]
        M=1-p['chi']*p['d']*Q.square();base=PI.square()/4
        axial=p['chi']*(base/2-p['kappa']) if self.mode=='feedback' else p['chi']*base/2
        first=min(F(axial.lo),F((M*base-e).lo));second=min(F(axial.lo),F((9*M*base-e).lo))
        if M.lo<=0 or first<=0:raise ValueError('continuous positive form unavailable')
        return {'H':H,'C':C,'V':V,'first_lower':first,'second_lower':second}

def temple(ray,delta,second,first):
    if ray.hi>=second:raise ValueError('strict second-eigenvalue gap unavailable')
    lo=max(F(first),F((I(ray.lo)-I(delta)/(I(second)-I(ray.hi))).lo));hi=F(ray.hi)
    if not 0<lo<=hi:raise ValueError('positive first eigenvalue not enclosed')
    return [str(lo),str(hi)]

def enclose(field,axial,torsion,anchor,cells):
    a=list(map(F,axial));t=list(map(F,torsion));anchor=F(anchor)
    if len(a)!=len(t) or not 1<=len(a)<=12 or cells<4:raise ValueError('bounded paired sine trial required')
    norm=sum(v*v for v in a+t)/2
    if norm<=0:raise ValueError('zero trial refused')
    b=field.bounds();H0,H1,H2=b['H'];C0,C1,C2=b['C'];V0,V1,V2=b['V'];A=sums(a);T=sums(t);chi=field.chi
    energy2=2*chi*(H2*A[1]*T[1]+2*H1*(A[2]*T[1]+A[1]*T[2])+H0*(A[3]*T[1]+2*A[2]*T[2]+A[1]*T[3]))
    energy2+=C2*T[1].square()+4*C1*T[1]*T[2]+2*C0*(T[2].square()+T[1]*T[3])
    energy2+=V2*T[0].square()+4*V1*T[0]*T[1]+2*V0*(T[1].square()+T[0]*T[2])
    ga=sum((abs(v)*mag(chi*(PI*F(2*j+1,2)).square()-field.gamma-anchor)*(PI*F(2*j+1,2)) for j,v in enumerate(a)),I(0))
    gt=sum((abs(v)*mag((PI*F(2*j+1,2)).square()-anchor)*(PI*F(2*j+1,2)) for j,v in enumerate(t)),I(0))
    ga+=chi*(H0*T[3]+2*H1*T[2]+H2*T[1])
    gt+=chi*(H0*A[3]+2*H1*A[2]+H2*A[1])+C0*T[3]+2*C1*T[2]+C2*T[1]+V0*T[1]+V1*T[0]
    diagonal=sum((v*v*(chi*(PI*F(2*j+1,2)).square()-field.gamma)/2 for j,v in enumerate(a)),I(0))
    diagonal+=sum((v*v*(PI*F(2*j+1,2)).square()/2 for j,v in enumerate(t)),I(0))
    ray=I(0);residual=I(0);prepared_a,prepared_t=prepare(a),prepare(t)
    for j in range(cells):
        s=F(2*j+1,2*cells);values=basis(j,cells,len(a));v,vp,vpp=evaluate(prepared_a,values);u,up,upp=evaluate(prepared_t,values);h,hp,C,Cp,V=field.state(s)
        ray+=(2*chi*h*vp*up+C*up.square()+V*u.square())/cells
        gv=-chi*vpp-chi*h*upp-chi*hp*up-(field.gamma+anchor)*v
        gu=-upp-chi*h*vpp-chi*hp*vp-C*upp-Cp*up+(V-anchor)*u
        residual+=((mag(gv)+ga/(2*cells)).square()+(mag(gu)+gt/(2*cells)).square())/cells
    error=upper(energy2/(24*cells*cells));R=(diagonal+ray+I(-error,error))/norm;delta=upper(residual/norm)
    out={'method':'two_field_continuous_Rayleigh_Temple','cells':cells,'trial_axial_coefficients_exact':[str(v) for v in a],'trial_torsion_coefficients_exact':[str(v) for v in t],'trial_norm_exact':str(norm),'anchor_exact':str(anchor),'Rayleigh_interval':R.dump(),'anchor_residual_norm_squared_upper':str(delta),'second_eigenvalue_lower':str(b['second_lower']),'coercivity_first_lower':str(b['first_lower']),'lambda_interval':temple(R,delta,b['second_lower'],b['first_lower']),'Rayleigh_midpoint_error_upper':str(upper(I(error)/norm)),'energy_second_derivative_upper':str(energy2.hi),'residual_derivative_bounds_upper':[str(ga.hi),str(gt.hi)]}
    return out

def zero_spin(par,cells):
    if par['kappa'].hi!=0 or par['eta'].hi!=0 or par['chi'].lo<=1:raise ValueError('exact zero-spin identity unavailable')
    base=PI.square()/4;second=min(F((par['chi']*base).lo),F((9*base).lo))
    return {'method':'zero_spin_exact_continuum_identity','cells':cells,'trial_axial_coefficients_exact':['0']*12,'trial_torsion_coefficients_exact':['1']+['0']*11,'trial_norm_exact':'1/2','anchor_exact':str((F(base.lo)+F(base.hi))/2),'Rayleigh_interval':base.dump(),'anchor_residual_norm_squared_upper':'0','second_eigenvalue_lower':str(second),'coercivity_first_lower':str(base.lo),'lambda_interval':base.dump(),'Rayleigh_midpoint_error_upper':'0','energy_second_derivative_upper':'0','residual_derivative_bounds_upper':['0','0'],'identity_scope':'Same zero-spin continuum operator in both models;does not assert finite-matrix serialization equality.'}

