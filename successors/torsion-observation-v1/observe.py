"""Saint-Venant torsion and augmented local material-information analysis."""
from decimal import Context,Decimal as D,ROUND_HALF_EVEN,ROUND_FLOOR,ROUND_CEILING,localcontext
from fractions import Fraction as F
from itertools import product
import importlib.util
from pathlib import Path

p=Path(__file__).resolve().parent.parent/'blade-identifiability-v1/identify.py'
spec=importlib.util.spec_from_file_location('torsion_parent_information',p)
parent=importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
PI=parent.e.r.spectral.PI


def context(rounding=ROUND_HALF_EVEN):return Context(prec=90,rounding=rounding)
def dec(q):
    q=F(q);return D(q.numerator)/D(q.denominator)


def outward(q,up=False):
    with localcontext(context(ROUND_CEILING if up else ROUND_FLOOR)):
        return dec(q)


def pi_certificate():
    def atan_bounds(den,n):
        total=sum((F((-1)**k,(2*k+1)*den**(2*k+1)) for k in range(n)),F(0))
        remainder=F(1,(2*n+1)*den**(2*n+1))
        return (total,total+remainder) if n%2==0 else (total-remainder,total)
    a,b=atan_bounds(5,48),atan_bounds(239,16)
    lo,hi=16*a[0]-4*b[1],16*a[1]-4*b[0]
    outer=(PI,PI+F(1,10**49))
    if not outer[0]<=lo<hi<=outer[1]:raise ArithmeticError('inherited pi point not enclosed by Machin certificate')
    return {'pi_outer_exact':list(map(str,outer)),'Machin_inner_exact':[str(lo),str(hi)],
            'identity':'pi=16atan(1/5)-4atan(1/239);alternating rational remainders'}


def geometry(card):
    g=card['geometry'];c,t,L=(F(g[k]) for k in ['chord_m','thickness_m','span_m'])
    if not 0<t<=c<=1 or not 0<L<=10 or c/t>20:raise ValueError('bounded positive rectangular geometry required')
    return c,t,L,c*t*(c*c+t*t)/12


def section(card,terms):
    if type(terms) is not int or not 2<=terms<=256:raise ValueError('bounded series term count required')
    c,t,L,Ip=geometry(card);certificate=pi_certificate();pl,pu=map(F,certificate['pi_outer_exact'])
    lower=D(0);upper=D(0)
    for k in range(terms):
        n=2*k+1
        xl,xu=outward(n*pl*c/t),outward(n*pu*c/t,True)
        with localcontext(context()):
            el=(-xu).exp().next_minus();eu=(-xl).exp().next_plus()
        ql=(1-F(eu))/(1+F(eu));qu=(1-F(el))/(1+F(el))
        with localcontext(context(ROUND_FLOOR)):lower+=outward(ql/n**5)
        with localcontext(context(ROUND_CEILING)):upper+=outward(qu/n**5,True)
    n0=2*terms+1;tail=F(1,n0**5)+F(1,8*n0**4)
    base=c*t**3/3;cl=192*t/(pu**5*c);cu=192*t/(pl**5*c)
    jl=outward(base*(1-cu*(F(upper)+tail)));ju=outward(base*(1-cl*F(lower)),True)
    if not 0<jl<ju:raise ArithmeticError('invalid section enclosure')
    with localcontext(context()):mid=(jl+ju)/2
    return {'terms':terms,'J_lower_exact':str(F(jl)),'J_upper_exact':str(F(ju)),
            'J_mid_m4':mid,'Ip_exact':str(Ip),'Q_lower_exact':str(F(jl)/(Ip*L*L)),
            'Q_upper_exact':str(F(ju)/(Ip*L*L)),'positive_series_tail_upper_exact':str(tail)}


def frequency(card,nu,sec):
    with localcontext(context()):
        _,_,L,Ip=geometry(card);nu=F(nu)
        if not -1<nu<F(1,2):raise ValueError('isotropic Poisson domain required')
        material=card['material'];ratio=F(material['youngs_modulus_Pa'])/(2*(1+nu)*F(material['density_kg_m3']))
        if ratio<=0:raise ValueError('positive shear-modulus/density ratio required')
        a=outward(ratio*F(sec['J_lower_exact'])/Ip).sqrt().next_minus()
        b=outward(ratio*F(sec['J_upper_exact'])/Ip,True).sqrt().next_plus()
        lo=outward(F(a)/(4*L));hi=outward(F(b)/(4*L),True)
        return {'nu':str(nu),'G_over_rho_exact':str(ratio),'frequency_Hz':(lo+hi)/2,
                'frequency_lower_exact':str(F(lo)),'frequency_upper_exact':str(F(hi)),
                'boundary':'nonrotating,uniform,root twist fixed,tip torque zero;one-dimensional Saint-Venant model'}


def augmented(s2,s3,nu,epsilons,geometry_budgets):
    a,b=F(s2),F(s3);delta=b-a;nu=F(nu)
    if delta==0:raise ArithmeticError('rank-deficient flap pair')
    J=[[F(1,2)-s,s,s] for s in [a,b]]+[[F(0),F(1,2),F(0)]]
    inverse=[[2*b/delta,-2*a/delta,F(0)],[F(0),F(0),F(2)],[(2*b-1)/delta,(1-2*a)/delta,F(-2)]]
    M=[[*row,v] for row,v in zip(inverse,[F(0),F(-1),F(1)])]
    full=[[F(1,2)-s,s,F(-1,2),s] for s in [a,b]]+[[F(0),F(1,2),F(-1,2),F(0)]]
    extended=[[*row,F(0) if i<2 else F(1,2)] for i,row in enumerate(full)]
    nurow=[(1+nu)*(M[0][i]-M[1][i]) for i in range(4)]
    boxes=[]
    for epsilon in map(F,epsilons):
        for gamma in map(F,geometry_budgets):
            if epsilon<=0 or gamma<0:raise ValueError('positive reading and nonnegative geometry budgets required')
            limits=[epsilon]*3+[gamma];dimensions=3 if gamma==0 else 4;corners=[]
            for signs in product([-1,1],repeat=dimensions):
                error=[limits[i]*signs[i] if i<dimensions else F(0) for i in range(4)]
                group=[sum(v*w for v,w in zip(row,error)) for row in M]
                corners.append({'input_error_exact':list(map(str,error)),'group_error_exact':list(map(str,group)),
                                'conditional_nu_linear_error_exact':str(sum(v*w for v,w in zip(nurow,error)))})
            boxes.append({'log_frequency_budget_exact':str(epsilon),'log_Q_budget_exact':str(gamma),
                          'group_error_radii_exact':[str(sum(abs(v)*w for v,w in zip(row,limits))) for row in M],
                          'conditional_nu_linear_radius_exact':str(sum(abs(v)*w for v,w in zip(nurow,limits))),
                          'corners':corners})
    with localcontext(context()):
        A=[[dec(sum(J[k][i]*J[k][j] for k in range(3))) for j in range(3)] for i in range(3)]
        values,_,_=parent.e.r.spectral.jacobi(A)
        condition=(max(values)/min(values)).sqrt()
    return {'group_order':['ln(E/rho)','ln(G/rho)','ln(kappa_s)'],
            'observation_order':['ln(RPM_2P)','ln(RPM_3P)','ln(f_torsion)'],
            'J_exact':[[str(v) for v in row] for row in J],
            'inverse_exact':[[str(v) for v in row] for row in inverse],
            'error_map_with_logQ_exact':[[str(v) for v in row] for row in M],
            'full_material_J_exact':[[str(v) for v in row] for row in full],
            'extended_material_logQ_J_exact':[[str(v) for v in row] for row in extended],
            'remaining_common_scale_null_exact':['1','1','1','0'],
            'free_logQ_additional_null_exact':['0','1','0','-1','-1'],
            'conditional_nu_error_row_exact':list(map(str,nurow)),
            'known_Q_group_rank':3,'two_norm_condition_number':condition,'error_boxes':boxes,
            'scope':'Numerical local design analysis;no measured parameters or physical confidence intervals.'}
