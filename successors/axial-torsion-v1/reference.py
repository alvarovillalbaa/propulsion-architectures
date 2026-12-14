"""Exact finite-matrix inertia and a continuum axial-inertia comparison bound."""
from fractions import Fraction as F
from math import lcm
import math
from upstream import I,PI,reference as old


def inertia(matrix,lam,mask):
    """Exact symmetric Bareiss leading-minor signs; zero pivots are refused."""
    n=len(matrix);values=[[F(x) for x in row] for row in matrix]
    if n!=len(mask) or any(len(row)!=n for row in values):raise ValueError('matrix shape')
    if any(values[i][j]!=values[j][i] for i in range(n) for j in range(n)):raise ValueError('matrix not symmetric')
    for i in range(n):values[i][i]-=F(lam)*mask[i]
    scale=lcm(*(v.denominator for row in values for v in row));a=[[int(v*scale) for v in row] for row in values]
    previous=1;negative=0
    for k in range(n):
        pivot=a[k][k]
        if not pivot:raise ValueError('exact leading minor zero;no inertia conclusion')
        if pivot*previous<0:negative+=1
        if k==n-1:break
        for i in range(k+1,n):
            for j in range(i,n):
                numerator=pivot*a[i][j]-a[i][k]*a[k][j]
                quotient,remainder=divmod(numerator,previous)
                if remainder:raise ArithmeticError('Bareiss exact divisibility failed')
                a[i][j]=a[j][i]=quotient
        previous=pivot
    return negative


def enclose(matrix,point,index,mask,tolerance):
    point=F(point);delta=F(tolerance)*max(F(1),abs(point));lo,hi=point-delta,point+delta
    left,right=inertia(matrix,lo,mask),inertia(matrix,hi,mask)
    if (left,right)!=(index,index+1):raise ArithmeticError('point not isolated at declared matrix tolerance:'+str((left,right,index)))
    return {'lambda_interval_exact':[str(lo),str(hi)],'inertia_at_endpoints':[left,right]}


def continuum(par,parent,pitch,card,section,nu):
    eta=I(par['eta'].hi);g=card['geometry'];A=F(g['chord_m'])*F(g['thickness_m']);L=F(g['span_m']);Ip=par['Ip']
    if not 0<=par['eta'].lo<=par['eta'].hi<2:raise ValueError('parent contraction scope not admitted')
    d=Ip/(A*L*L);J=I(section['J_lower_exact'],section['J_upper_exact'])
    chi=I(2*(1+F(nu))*Ip)/J
    axial=chi*PI.square()/4
    U=F(parent['continuum_model_proof']['spectrum']['lambda_interval'][1])
    if not 0<U<axial.lo:raise ValueError('quasistatic first mode not below the axial gap')
    constant=F(pitch) in (0,F(1,2)) or par['eta'].hi==0
    Q=eta/2;A1=eta*par['ratio']*(par['root']+1);T2=eta/2+A1*Q
    H=I(0) if constant else I(d).sqrt()*(Q+2*T2/PI)
    c=I(1)/(1-I(U)/I(axial.lo))
    ratio=I(1) if constant else (I(1)/(1+c*H.square())).sqrt()
    # The strict case requires theta in(0,pi/2), and lambda_QS > max(V).
    profile=parent['source_profile']
    error=F(parent['continuum_model_proof']['equilibrium']['uniform_profile_error_upper_rad'])
    interior=min(map(F,profile))-error>0 and max(map(F,profile))+error<F(PI.lo)/2
    lowerQS=F(parent['continuum_model_proof']['spectrum']['lambda_interval'][0])
    strict=(not constant) and par['eta'].lo>0 and interior and lowerQS>eta.hi
    freq=parent['continuum_model_proof']['frequency_interval_Hz'];full=freq[0] if constant else str((I(freq[0])*I(ratio.lo)).lo)
    # Young's inequality with1/2 gives a two-component coercivity check.
    hmax=I(0) if constant else I(d).sqrt()*Q
    torsion=1-chi*hmax.square();lower_pair=min((chi*PI.square()/8).lo,(torsion*PI.square()/4-eta).lo)
    if torsion.lo<=0 or lower_pair<=0:raise ValueError('positive two-field coercivity not admitted')
    return {'chi_interval':chi.dump(),'d_exact':str(d),'axial_first_gap_lower':str(axial.lo),
            'parent_lambda1_upper_exact':str(U),'slave_displacement_operator_norm_upper':str(H.hi),
            'resolvent_factor_upper':str(c.hi),'frequency_ratio_to_parent_interval':[str(ratio.lo),'1'],
            'frequency_reduction_upper':str((1-I(ratio.lo)).hi),
            'first_coupled_frequency_interval_Hz':[full,freq[1]],
            'exact_zero_coupling':constant,'strict_softening_proved':strict,
            'two_field_coercivity_lower':str(lower_pair),
            'parent_authored_strain_screen':parent['authored_strain_screen_status'],
            'scope':'Continuum first-frequency ratio under inherited reference dead load and linearized two-field mass. No new physical calibration or exact point eigenfrequency.'}


class GaussField:
    """Separate point background: Gauss sine integrals and bracketed cubic inversion."""
    def __init__(self,profile,eta,ratio,root,cubic,chi,d):
        self.p=list(map(float,profile));self.n=len(profile)-1
        self.eta,self.ratio,self.root,self.b,self.chi,self.d=eta,ratio,root,cubic,chi,d
        self.constant=eta==0 or all(v==self.p[0] for v in self.p)
        self.tail=[0.0]*(self.n+1)
        for j in range(self.n-1,-1,-1):self.tail[j]=self.tail[j+1]+self.integral(self.p[j],self.p[j+1],1/self.n)

    @staticmethod
    def integral(a,b,length):
        mid=(a+b)/2;shift=(b-a)/(2*math.sqrt(3))
        return length*(math.sin(2*(mid-shift))+math.sin(2*(mid+shift)))/2

    def state(self,s):
        j=min(int(s*self.n),self.n-1);t=s*self.n-j;angle=self.p[j]*(1-t)+self.p[j+1]*t
        q=-self.eta*(self.tail[j+1]+self.integral(angle,self.p[j+1],(j+1)/self.n-s))/2
        a=1+self.eta*self.ratio*((self.root+1)**2-(self.root+s)**2)/2
        lo,hi=sorted([0.0,q/a])
        if self.constant:z=0.0
        else:
            for _ in range(54):
                z=(lo+hi)/2
                if a*z+self.b*z*z*z>q:hi=z
                else:lo=z
            z=(lo+hi)/2
        h=math.sqrt(self.d)*z
        return self.chi,h,a+3*self.b*z*z,self.eta*math.cos(2*angle)


def independent_matrix(field,order,cells,return_scalar=False):
    samples=[];shift=1/(2*math.sqrt(3))
    for j in range(cells):
        for sign in [-1,1]:
            s=(j+.5+sign*shift)/cells;chi,h,k,V=field.state(s)
            freq=[(2*i+1)*math.pi/2 for i in range(order)]
            u=[math.sin(w*s) for w in freq];du=[w*math.cos(w*s) for w in freq]
            combined=du+[h*v for v in du];torsion=[0.0]*order+du;value=[0.0]*order+u
            samples.append((chi,k,V,combined,torsion,value))
    n=2*order;matrix=[[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i,n):
            x=math.fsum((chi*a[i]*a[j]+k*b[i]*b[j]+V*c[i]*c[j])/cells for chi,k,V,a,b,c in samples)
            matrix[i][j]=matrix[j][i]=x
    if not return_scalar:return matrix
    scalar=[[math.fsum((k*b[order+i]*b[order+j]+V*c[order+i]*c[order+j])/cells for chi,k,V,a,b,c in samples) for j in range(order)] for i in range(order)]
    return matrix,scalar
