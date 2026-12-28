"""Continuous monotone-law fixed point and variable-rigidity Temple enclosure."""
from decimal import Decimal as D
from fractions import Fraction as F
from functools import lru_cache
from arithmetic import I,pi_bounds,trig_box
import solver

PI=pi_bounds()


def power(x,n):
    y=I(1)
    for _ in range(n):y=y*x
    return y


def parameters(card,section,nu,rpm,pitch):
    g=card['geometry'];L,c,t,r0=map(F,[g['span_m'],g['chord_m'],g['thickness_m'],g['root_radius_m']])
    if not 0<t<c or not L>0 or r0<0 or not -1<F(nu)<F(1,2) or F(rpm)<0 or not 0<=F(pitch)<=F(1,2):raise ValueError('registered positive rectangular/isotropic domain required')
    A=c*t;Ip=A*(c*c+t*t)/12;delta=A*(c*c-t*t)/12;variance=A*(c**4+t**4)/180
    erho=F(card['material']['youngs_modulus_Pa'])/F(card['material']['density_kg_m3']);grho=erho/(2*(1+F(nu)))
    J=I(section['J_lower_exact'],section['J_upper_exact']);omega=PI*F(rpm)/30
    eta=omega.square()*delta*L*L/(I(grho)*J);scale=I(grho)*J/(Ip*L*L)
    cubic=I(1+F(nu))*variance/(J*L*L)
    return {'eta':eta,'scale':scale,'beta':PI*F(pitch),'cubic':cubic,'ratio':Ip/delta,'root':r0/L,
            'prestrain_factor':omega.square()*L*L/(2*erho),'Ip_over_A':Ip/A,'corner_r2':(c*c+t*t)/4,'L':L,
            'area':A,'Ip':Ip,'section_variance':variance,'pi':PI}


def constitutive_inverse(a,b,q):
    a,b,q=I(a),I(b),I(q)
    if a.lo<1 or b.lo<0:raise ValueError('strongly monotone law required')
    mid=lambda x:(float(x.lo)+float(x.hi))/2
    guess=F(format(solver.inverse(mid(a),mid(b),mid(q)),'.17g'))
    residual=I(guess)*a+b*guess*guess*guess-q
    error=(I(residual.absmax())/I(a.lo)).hi
    result=I(guess)+I(-F(error),F(error))
    return result


class Profile:
    def __init__(self,par,pitch,profile):
        self.par=par;self.pitch=F(pitch);self.p=list(map(F,profile));self.n=len(profile)-1
        if self.n<2 or any(abs(x)>2 for x in self.p):raise ValueError('bounded nonempty profile required')
        if not 0<=par['eta'].lo<=par['eta'].hi<2:raise ValueError('strict contraction domain required')
        self.constant=self.pitch in (0,F(1,2)) or par['eta'].hi==0
        self.tail=[I(0)]*(self.n+1)
        self.cos=[trig_box(I(2*x),True) for x in self.p] if not self.constant else []
        for j in range(self.n-1,-1,-1):self.tail[j]=self.tail[j+1]+self.integral(j,F(j,self.n))

    def point(self,s):
        j=min(int(s*self.n),self.n-1);t=s*self.n-j
        return self.p[j]*(1-t)+self.p[j+1]*t

    def integral(self,j,s):
        if self.constant:return I(0)
        left=self.point(s);right=self.p[j+1];length=F(j+1,self.n)-s
        if not length:return I(0)
        if left==right:return trig_box(I(2*left))*length
        return (trig_box(I(2*left),True)-self.cos[j+1])*length/(2*(right-left))

    @lru_cache(None)
    def flux(self,s):
        if self.constant:return I(0)
        j=min(int(s*self.n),self.n-1)
        return -self.par['eta']*(self.tail[j+1]+self.integral(j,s))/2

    def a(self,s):
        p=self.par;d=(p['root']+1)**2-(p['root']+s)**2
        return 1+p['eta']*p['ratio']*d/2

    def derivative_a(self,s):return -self.par['eta']*self.par['ratio']*(self.par['root']+s)

    def equilibrium(self,m):
        eta=self.par['eta'];b=self.par['cubic'];beta=self.par['beta'];n=self.n;h=F(1,n)
        if m%n:raise ValueError('integration must refine profile mesh')
        if self.constant:
            err=max((I(v)-beta).absmax() for v in self.p)
            return {'method':'exact_constant_model_equilibrium','nodal_map_residual_upper':str(err),
                    'quadrature_error_upper':'0','interpolation_error_upper':'0','contraction_factor_upper':str((eta/2).hi),
                    'uniform_profile_error_upper_rad':str(err),'unique_global_equilibrium_under_model':True}
        p_slope=max(abs(v-u)/h for u,v in zip(self.p,self.p[1:]));e=I(eta.hi);Q=e/2
        A1=e*self.par['ratio']*(self.par['root']+1);A2=e*self.par['ratio']
        Z1=e/2+A1*Q;Z2=e*p_slope+A2*Q+2*A1*Z1+6*b*Q*Z1.square()
        integration=(Z2/(24*m*m)).hi;interpolation=(Z1*h*h/8).hi
        sums=[I(0)]
        for j in range(m):
            s=F(2*j+1,2*m);value=constitutive_inverse(self.a(s),b,self.flux(s))
            sums.append(sums[-1]+value/m)
        residual=D(0)
        for i,v in enumerate(self.p):residual=max(residual,(I(v)-beta-sums[i*(m//n)]).absmax())
        error=((I(residual)+I(integration)+I(interpolation))/(1-eta/2)).hi
        return {'method':'continuous_monotone_fixed_point_residual','nodal_map_residual_upper':str(residual),
                'quadrature_error_upper':str(integration),'interpolation_error_upper':str(interpolation),
                'contraction_factor_upper':str((eta/2).hi),'uniform_profile_error_upper_rad':str(error),
                'unique_global_equilibrium_under_model':True}

    def state(self,s,error):
        eta=self.par['eta'];b=self.par['cubic'];a=self.a(s);ap=self.derivative_a(s)
        if self.constant:
            theta=self.par['beta'];z=I(0);z2=I(0)
            V=eta*(1 if self.pitch==0 else -1 if self.pitch==F(1,2) else 0)
        else:
            theta=I(self.point(s))+I(-F(error),F(error))
            q=self.flux(s)+I(-1,1)*eta*F(error)*(1-s)
            z=constitutive_inverse(a,b,q)
            z2=(eta*trig_box(2*theta)/2-ap*z)/(a+3*b*z.square())
            V=eta*trig_box(2*theta,True)
        K=a+3*b*z.square();Kp=ap+6*b*z*z2
        return K,Kp,V,z


@lru_cache(None)
def basis(j,m):
    s=F(2*j+1,2*m);angle=PI*s/2;u=trig_box(angle);v=trig_box(angle,True)
    sine=[u,3*u-4*power(u,3),16*power(u,5)-20*power(u,3)+5*u]
    cosine=[v,4*power(v,3)-3*v,16*power(v,5)-20*power(v,3)+5*v]
    return tuple((sine[i],cosine[i],PI*F(2*i+1,2)) for i in range(3))


def spectral_enclosure(field,error,coefficients,anchor,m):
    p=field.par;eta=p['eta'];b=p['cubic'];co=list(map(F,coefficients))
    if len(co)!=3 or co[0]!=1 or any(abs(x)>1 for x in co):raise ValueError('registered nonzero three-sine trial required')
    norm=sum(x*x for x in co)/2;anchor=F(anchor);base=PI.square()/4
    if eta.hi==0:
        return {'method':'zero_spin_exact_model_identity','lambda_interval':base.dump(),'Rayleigh_interval':base.dump(),
                'anchor_residual_norm_squared_upper':'0','second_eigenvalue_lower':str((9*base).lo),'trial_norm_exact':str(norm)}
    e=I(eta.hi);B=I(b.hi);Z=e/2
    A1=e*p['ratio']*(p['root']+1);A2=e*p['ratio'];T2=e/2+A1*Z
    K1=A1+6*B*Z*T2;T3=e*Z+A2*Z+(K1+A1)*T2
    K2=A2+6*B*(T2.square()+Z*T3);K0=field.a(F(0))+3*B*Z.square()
    Q1=2*e*Z;Q2=4*e*Z.square()+2*e*T2
    limits=[sum((abs(c)*power(PI*F(2*i+1,2),d) for i,c in enumerate(co)),I(0)) for d in range(4)]
    s0,s1,s2,s3=limits
    E2=K2*s1.square()+4*K1*s1*s2+2*K0*(s2.square()+s1*s3)+Q2*s0.square()+4*Q1*s0*s1+2*e*(s1.square()+s0*s2)
    tail=sum((I(abs(c))*I((power(PI*F(2*i+1,2),2)-anchor).absmax())*(PI*F(2*i+1,2)) for i,c in enumerate(co)),I(0))
    G1=(K0-1)*s3+2*K1*s2+K2*s1+Q1*s0+e*s1+tail
    ray=I(0);residual=I(0)
    for j in range(m):
        s=F(2*j+1,2*m);K,Kp,V,z=field.state(s,error);values=basis(j,m)
        u=sum((c*x[0] for c,x in zip(co,values)),I(0))
        du=sum((c*x[1]*x[2] for c,x in zip(co,values)),I(0))
        ddu=sum((-c*x[0]*x[2].square() for c,x in zip(co,values)),I(0))
        ray+=(K*du.square()+V*u.square())/m
        g=-K*ddu-Kp*du+(V-anchor)*u
        residual+=(I(g.absmax())+G1/(2*m)).square()/m
    quadrature=E2/(24*m*m)
    R=(ray+I(-F(quadrature.hi),F(quadrature.hi)))/norm
    delta=(residual/norm).hi;upper2=(9*base-eta).lo
    if R.hi>=upper2:raise ValueError('Temple spectral gap not admitted')
    lo=max((I(R.lo)-I(delta)/(I(upper2)-I(R.hi))).lo,(base-eta).lo)
    hi=min(R.hi,(K0*base+eta).hi)
    if not 0<lo<=hi:raise ValueError('positive first frequency not enclosed')
    return {'method':'variable_rigidity_continuous_Rayleigh_Temple','lambda_interval':[str(lo),str(hi)],
            'Rayleigh_interval':R.dump(),'anchor_residual_norm_squared_upper':str(delta),
            'second_eigenvalue_lower':str(upper2),'trial_norm_exact':str(norm),
            'Rayleigh_midpoint_error_upper':str((quadrature/norm).hi),'residual_derivative_bound_upper':str(G1.hi)}


def strain_screen(field,error,limit):
    p=field.par;root=p['root'];N0=p['prestrain_factor']*((root+1)**2-root**2)
    Z=I(0) if field.constant else p['eta']/2;factor=Z.square()/(2*p['L']*p['L'])
    lower=-p['Ip_over_A']*factor
    upper=N0+(p['corner_r2']-p['Ip_over_A'])*factor
    bound=max(lower.absmax(),upper.absmax())
    status='FAIL' if N0.lo>F(limit) else 'PASS' if bound<=F(limit) else 'INDETERMINATE'
    extension=p['prestrain_factor']*(root+F(2,3))
    extension=I(extension.lo,extension.hi)-I(0,(p['Ip_over_A']*factor).hi)
    return {'authored_max_abs_normal_strain':str(F(limit)),'preload_root_strain_interval':N0.dump(),
            'global_abs_fiber_normal_strain_upper':str(bound),'status':status,
            'tip_extension_over_span_interval':extension.dump(),
            'interpretation':'Authored small-strain screen only;not yield strength,allowable or physical operating qualification.'}


def certify(par,pitch,mesh,m,limit):
    field=Profile(par,pitch,mesh['profile']);eq=field.equilibrium(m);err=eq['uniform_profile_error_upper_rad']
    spec=spectral_enclosure(field,err,mesh['trial_sine_coefficients'],mesh['lambda_numerical'],m)
    freq=(par['scale']*I(*spec['lambda_interval'])).sqrt()/(2*PI)
    theta=par['beta'] if field.constant else I(F(mesh['profile'][-1]))+I(-F(err),F(err))
    return {'equilibrium':eq,'spectrum':spec,'frequency_interval_Hz':freq.dump(),
            'tip_elastic_twist_interval_rad':(theta-par['beta']).dump(),
            'strain_screen':strain_screen(field,err,limit),
            'cubic_tangent_rigidity_increment_global_upper':str((3*par['cubic']*(par['eta']/2).square()).hi)}
