"""Continuous two-component contraction, static screens and broad spectral bounds."""
from fractions import Fraction as F
from upstream import I,PI,trig_box,reference

def upper(x):return F(I(x).hi)
def absolute(x):return F(I(x).absmax())
def parameters(par):
    out=dict(par);out['kappa']=2*par['prestrain_factor'];return out

def domain(p):
    k,e,c=I(p['kappa'].hi),I(p['eta'].hi),I(p['chi'].hi);d=p['d'];r=p['root']
    if k.lo<0 or k.hi>=1 or e.hi>=2:raise ValueError('registered contraction range')
    W=k*(r/2+F(1,3))/(1-k/2)
    invariant=k*(r+F(1,2))-d*e.square()/8
    # Correlated kappa/eta are used here only at zero spin;otherwise demand a lower margin.
    margin=I(p['kappa'].lo)*(r+F(1,2))-d*e.square()/8
    if p['kappa'].hi and margin.lo<=0:raise ValueError('nonnegative-extension invariant unavailable')
    Lww=k/2+d*c*k*e.square()/16;Lwt=d*e.square()/6;Ltw=c*k*e/6;Ltt=e/2
    values=[Lww,Lwt,Ltw,Ltt];a,b,c0,d0=[I(v.hi) for v in values]
    det=(1-a)*(1-d0)-b*c0
    if max((a+b).hi,(c0+d0).hi)>=1 or det.lo<=0:raise ValueError('two-component contraction unavailable')
    return W,[a,b,c0,d0],det,margin

def error_from_residual(L,rw,rt):
    a,b,c,d=L;det=(1-a)*(1-d)-b*c
    ew=((1-d)*rw+b*rt)/det;et=(c*rw+(1-a)*rt)/det
    return upper(ew),upper(et)

class Field:
    def __init__(self,p,pitch,w,theta):
        self.p=p;self.w=list(map(F,w));self.t=list(map(F,theta));self.n=len(w)-1
        self.constant=p['eta'].hi==0 or F(pitch) in (0,F(1,2))
        if len(theta)!=len(w) or self.n<2:raise ValueError('paired profiles')
        self.angle=reference.Profile(p,pitch,theta)
        self.tail=[F(0)]*(self.n+1)
        for j in range(self.n-1,-1,-1):self.tail[j]=self.tail[j+1]+(self.w[j]+self.w[j+1])/(2*self.n)
    def point(self,values,s):
        j=min(int(s*self.n),self.n-1);t=s*self.n-j;return values[j]*(1-t)+values[j+1]*t
    def tension(self,s):
        j=min(int(s*self.n),self.n-1);w=self.point(self.w,s);length=F(j+1,self.n)-s
        return self.p['kappa']*(self.p['root']*(1-s)+(1-s*s)/2+self.tail[j+1]+(w+self.w[j+1])*length/2)
    def equilibrium(self,cells):
        p=self.p;W,L,det,margin=domain(p);h=F(1,self.n)
        if cells%self.n:raise ValueError('midpoints must align to profile cells')
        if self.w[0]!=0 or min(self.w)<0 or max(self.w)>W.hi:raise ValueError('candidate outside admitted extension rectangle')
        if any(absolute(I(v)-p['beta'])>upper(p['eta']/4)+F('1e-15') for v in self.t):raise ValueError('candidate pitch rectangle')
        e=I(p['eta'].hi);c=I(p['chi'].hi);k=I(p['kappa'].hi);b=I(p['cubic'].hi);Q=I(0) if self.constant else e/2
        Mw=max(abs(v-u)/h for u,v in zip(self.w,self.w[1:]));Mt=max(abs(v-u)/h for u,v in zip(self.t,self.t[1:]))
        A1=c*k*(p['root']+1+W);A2=c*k*(1+Mw)
        Z1=I(0) if self.constant else e/2+A1*Q
        Z2=I(0) if self.constant else e*Mt+A2*Q+2*A1*Z1+6*b*Q*Z1.square()
        W2=k*(p['root']+1+W)+p['d']*Q*Z1
        F2=k*(1+Mw)+p['d']*(Z1.square()+Q*Z2)
        sumw=I(0);sumt=I(0);rw=F(0);rt=absolute(I(self.t[0])-p['beta'])
        for j in range(cells):
            s=F(2*j+1,2*cells);n=self.tension(s)
            q=I(0) if self.constant else reference.constitutive_inverse(1+p['chi']*n,p['cubic'],self.angle.flux(s))
            sumw+= (n-p['d']*q.square()/2)/cells;sumt+=q/cells
            if (j+1)%(cells//self.n)==0:
                i=(j+1)//(cells//self.n);rw=max(rw,absolute(I(self.w[i])-sumw));rt=max(rt,absolute(I(self.t[i])-p['beta']-sumt))
        qw=upper(F2/(24*cells*cells));qt=upper(Z2/(24*cells*cells));iw=upper(W2*h*h/8);it=upper(Z1*h*h/8)
        ew,et=error_from_residual(L,I(rw+qw+iw),I(rt+qt+it))
        return {'method':'continuous_two_component_contraction','candidate_rectangle_verified':True,'invariant_extension_upper':str(W.hi),'nonnegative_extension_margin_lower':str(margin.lo),'L_upper':[str(v.hi) for v in L],'determinant_lower':str(det.lo),'nodal_residual_upper':[str(rw),str(rt)],'midpoint_error_upper':[str(qw),str(qt)],'interpolation_error_upper':[str(iw),str(it)],'uniform_extension_error_upper':str(ew),'uniform_pitch_error_upper_rad':str(et),'unique_equilibrium_in_admitted_rectangle':True}
    def consequences(self,eq,screen):
        p=self.p;W,_,_,_=domain(p);ew=F(eq['uniform_extension_error_upper']);et=F(eq['uniform_pitch_error_upper_rad']);e=I(p['eta'].hi);c=p['chi'];kappa=p['kappa'];Q=I(0) if self.constant else e/2
        n0=self.tension(F(0))+kappa*I(-ew,ew);tip=I(self.w[-1])+I(-ew,ew)
        # A separate invariant proves nonnegative centroidal strain;this does not qualify strength.
        root_corner_lower=max(F(0),F(n0.lo));global_upper=upper(I(n0.hi)+p['d']*Q.square())
        status='FAIL' if root_corner_lower>F(screen) else 'PASS' if global_upper<=F(screen) else 'INDETERMINATE'
        torsion=1-c*p['d']*Q.square();axial=c*(PI.square()/8-kappa)
        low=min(F(axial.lo),F((torsion*PI.square()/4-e).lo))
        Kmax=1+c*I(n0.hi)+3*p['cubic']*Q.square()+c*p['d']*Q.square()
        high=upper(Kmax*PI.square()/4+e)
        if low<=0:raise ValueError('continuous positivity unavailable')
        freq=(p['scale']*I(low,high)).sqrt()/(2*PI)
        return {'root_mean_fiber_strain_interval':n0.dump(),'tip_extension_over_L_interval':tip.dump(),'root_corner_strain_witness_lower':str(root_corner_lower),'global_fiber_strain_upper':str(global_upper),'authored_strain_screen':status,'authored_strain_threshold_exact':screen,'axial_spin_tangent_coefficient_interval':(c*kappa).dump(),'axial_operator_gap_interval':(c*(PI.square()/4-kappa)).dump(),'continuum_lambda1_interval':[str(low),str(high)],'continuum_frequency_interval_Hz':freq.dump(),'continuum_scope':'Coercivity lower and pure-torsion one-sine Rayleigh upper;not an exact point frequency,spatial-error certificate or tight parent comparison.','static_scope':'Reference-coordinate radial centrifugal feedback within inherited small-normal-strain and sectional kinematics;not qualified material strength.'}

def analytic_rod(p):
    k=p['kappa']
    if k.hi==0:return {'tip_extension_over_L_interval':['0','0'],'root_mean_fiber_strain_interval':['0','0']}
    x=k.sqrt();sn=trig_box(x);co=trig_box(x,True)
    return {'tip_extension_over_L_interval':(p['root']*(I(1)/co-1)+sn/(x*co)-1).dump(),'root_mean_fiber_strain_interval':(I(1)/co-1+p['root']*x*sn/co).dump()}

