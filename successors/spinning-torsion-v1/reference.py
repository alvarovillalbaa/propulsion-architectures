"""Continuous fixed-point residual and Rayleigh/Temple bounds; independent shooting."""
from functools import lru_cache
from fractions import Fraction as F
from decimal import Decimal as D
import math
from intervals import I,pi_bounds,trig_point,trig_box


def params(card,section,nu,rpm,pitch):
    g=card['geometry'];L,c,t=map(F,[g['span_m'],g['chord_m'],g['thickness_m']])
    if not 0<t<=c or not L>0 or not -1<F(nu)<F(1,2) or F(rpm)<0 or not 0<=F(pitch)<=F(1,2):
        raise ValueError('positive isotropic/geometry/rotation domain required')
    Ip=c*t*(c*c+t*t)/12;delta=c*t*(c*c-t*t)/12
    ratio=F(card['material']['youngs_modulus_Pa'])/(2*(1+F(nu))*F(card['material']['density_kg_m3']))
    J=I(section['J_lower_exact'],section['J_upper_exact']);pi=pi_bounds()
    scale=I(ratio)*J/(Ip*L*L);omega=pi*F(rpm)/30
    eta=omega.square()*delta/(I(ratio)*J)*L*L
    return dict(scale=scale,eta=eta,beta=pi*F(pitch),pi=pi,Ip=Ip,delta=delta,G_over_rho=ratio)


@lru_cache(None)
def weights(n):
    h=F(1,n);out=[]
    for i in range(n+1):
        s=i*h;row=[F(0)]*(n+1)
        for j in range(n):
            a=j*h
            left,right=(a*h/2+h*h/6,a*h/2+h*h/3) if j<i else (s*h/2,s*h/2)
            row[j]+=left;row[j+1]+=right
        out.append(tuple(row))
    return tuple(out)


def fixed_point_enclosure(eta,beta,profile):
    eta,beta=I(eta),I(beta);n=len(profile)-1
    if not 0<=eta.lo<=eta.hi<2 or n<2:
        raise ValueError('strict contraction and nonempty uniform grid required')
    values=list(map(F,profile));h=F(1,n)
    if any(abs(v)>2 for v in values):raise ValueError('bounded angular profile required')
    sine=[trig_point(2*v) for v in values]
    residual=D(0)
    for v,row in zip(values,weights(n)):
        mapped=beta-eta*sum((I(q)*s for q,s in zip(row,sine) if q),I(0))/2
        residual=max(residual,(I(v)-mapped).absmax())
    slope=max(abs(b-a)/h for a,b in zip(values,values[1:]))
    interpolation=eta*h*h/F(16)+eta*slope*slope*h*h/F(8)
    error=(I(residual)+interpolation)/(I(1)-eta/2)
    return {'nodal_map_residual_upper':str(residual),'profile_slope_upper_exact':str(slope),
            'continuous_map_interpolation_error_upper':str(interpolation.hi),
            'contraction_factor_upper':str((eta/2).hi),'uniform_profile_error_upper_rad':str(error.hi),
            'unique_global_equilibrium_under_model':True}


@lru_cache(None)
def sine_weights(m):
    pi=pi_bounds();out=[]
    for j in range(m):
        a,b=F(j,m),F(j+1,m)
        w=I(b-a)/2-(trig_box(pi*b)-trig_box(pi*a))/(2*pi)
        out.append(I(max(D(0),w.lo),w.hi))
    return out


def spectrum(eta,beta,pitch,profile,error,m):
    eta,beta=I(eta),I(beta);pi=pi_bounds();base=pi.square()/4
    if F(pitch) in (0,F(1,2)) or eta.hi==0:
        q=eta*(1 if F(pitch)==0 else -1 if F(pitch)==F(1,2) else 0)
        lam=base+q
        return {'method':'constant_potential_exact_model_identity','lambda_interval':lam.dump(),
                'Rayleigh_interval':lam.dump(),'residual_variance_upper':'0','second_eigenvalue_lower':str((9*base-eta).lo),'potential_range':q.dump()}
    v=list(map(F,profile));n=len(v)-1;err=F(error);mean=I(0);square=I(0);qlow=D(1);qhigh=D(-1)
    for j,w in enumerate(sine_weights(m)):
        # Piecewise-linear profile range over a quadrature cell, plus the proven
        # uniform continuous fixed-point error. The grid is a multiple of n.
        if m%n:raise ValueError('integration grid must refine profile grid')
        def value(s):
            i=min(int(s*n),n-1);t=s*n-i
            return v[i]*(1-t)+v[i+1]*t
        a,b=value(F(j,m)),value(F(j+1,m));theta=I(min(a,b)-err,max(a,b)+err)
        q=eta*trig_box(2*theta,True);qlow=min(qlow,q.lo);qhigh=max(qhigh,q.hi)
        mean+=2*w*q;square+=2*w*q.square()
    R=base+mean;variance=max(D(0),(square-mean.square()).hi)
    gap=(9*base-eta).lo
    if not R.hi<gap:raise ValueError('Temple spectral gap not proved')
    lower=(I(R.lo)-I(variance)/(I(gap)-I(R.hi))).lo
    lower=max(lower,(base+I(qlow)).lo)
    upper=min(R.hi,(base+I(qhigh)).hi)
    if lower<=0 or lower>upper:raise ValueError('positive first spectrum not enclosed')
    return {'method':'continuous_Rayleigh_Temple','lambda_interval':[str(lower),str(upper)],
            'Rayleigh_interval':R.dump(),'residual_variance_upper':str(variance),
            'second_eigenvalue_lower':str(gap),'potential_range':[str(qlow),str(qhigh)]}


def certify(par,pitch,profile,m):
    eq=fixed_point_enclosure(par['eta'],par['beta'],profile)
    spec=spectrum(par['eta'],par['beta'],pitch,profile,eq['uniform_profile_error_upper_rad'],m)
    frequency=(par['scale']*I(*spec['lambda_interval'])).sqrt()/(2*par['pi'])
    tip=I(F(profile[-1]))+I(-F(eq['uniform_profile_error_upper_rad']),F(eq['uniform_profile_error_upper_rad']))
    shift=tip-par['beta']
    stationary=(par['scale']*par['pi'].square()/4).sqrt()/(2*par['pi'])
    frozen=(par['scale']*(par['pi'].square()/4+par['eta']*trig_box(2*par['beta'],True))).sqrt()/(2*par['pi'])
    return dict(equilibrium=eq,spectrum=spec,tip_angle_interval_rad=tip.dump(),tip_elastic_twist_interval_rad=shift.dump(),
                frequency_interval_Hz=frequency.dump(),stationary_frequency_interval_Hz=stationary.dump(),
                frequency_ratio_to_stationary_interval=(frequency/stationary).dump(),
                frozen_pitch_frequency_interval_Hz=frozen.dump(),self_consistent_over_frozen_pitch_interval=(frequency/frozen).dump())


def shoot_equilibrium(eta,beta,n=2048):
    """Separate RK4 initial-slope BVP, used as a numerical control, not a proof."""
    if eta==0 or beta==0 or beta==math.pi/2:return beta
    h=1/n
    def integrate(slope):
        a,b=beta,slope
        for _ in range(n):
            f=lambda x:eta*math.sin(2*x)/2
            u1,v1=b,f(a);u2,v2=b+h*v1/2,f(a+h*u1/2)
            u3,v3=b+h*v2/2,f(a+h*u2/2);u4,v4=b+h*v3,f(a+h*u3)
            a+=h*(u1+2*u2+2*u3+u4)/6;b+=h*(v1+2*v2+2*v3+v4)/6
        return a,b
    lo,hi=-eta/2,0.0
    if integrate(lo)[1]>0 or integrate(hi)[1]<0:raise ArithmeticError('BVP slope bracket failed')
    for _ in range(46):
        mid=(lo+hi)/2
        if integrate(mid)[1]>0:hi=mid
        else:lo=mid
    return integrate((lo+hi)/2)[0]
