"""Vanishing positive-load family with a complete-function unit supremum."""
from fractions import Fraction as Q
import unit_records as record
import unit_sign

record.module('anchor_records',record.PARENT/'anchor_records.py')
anchor=record.module('_unit_anchor_model',record.PARENT/'anchor_model.py')

def parameters(parts,L,x):
    tl,th,pl,ph=anchor.point(parts,x)
    if not (0<parts[0][0]<=x<=parts[-1][1] and x>0 and L>0 and tl<=0<th and pl<=0<ph):return None
    K=1/x;t0=min(Q(1),th,L,ph/(x+K))/2
    assert 0<t0<=1 and t0<=L and x*t0+K*t0*t0<=ph
    return K,t0

def power(x,K,t):return x*t+K*t*t

def check(parts,L,x,t,p):
    curve=anchor.curves(parts,'LIPSCHITZ',L,x,t,p)
    clipped=[(a,b,T if T[0]*(a+b)/2+T[1]>0 else (Q(0),Q(0)),P,U) for a,b,T,P,U in curve]
    try:good,dual=anchor.gate.oracle(clipped,Q(0))
    except ArithmeticError:
        # The closed zero limit can have exact endpoint or repeated-root contact.
        for a,b,T,P,U in clipped:
            assert min(P[0]*y+P[1] for y in [a,b])>=0
            if not unit_sign.nonnegative(anchor.gate.polynomial(T,P,anchor.gate.K[1]),a,b):raise
        good,dual=True,None
    return good,dual,curve

def solve(parts,L,x,exponents):
    chosen=parameters(parts,L,x)
    if chosen is None:return {'status':'UNIT_CEILING_UNRESOLVED','reason':'ZERO_ANCHOR_SOURCE_MARGIN','J':x}
    K,t0=chosen;okay,dual,zero=check(parts,L,x,Q(0),Q(0))
    if not okay:return {'status':'UNIT_CEILING_UNRESOLVED','reason':'ZERO_LIMIT_GATE_REFUSED','J':x,'dual':dual}
    okay,dual,top=check(parts,L,x,t0,power(x,K,t0))
    if not okay:return {'status':'UNIT_CEILING_UNRESOLVED','reason':'TOP_EXTENSION_REFUSED','J':x,'dual':dual}
    samples=[]
    for n in exponents:
        t=t0/Q(2)**n;p=power(x,K,t);good,_,curve=check(parts,L,x,t,p);assert good
        minimum=min(P[0]*y+P[1] for a,b,T,P,U in curve for y in [a,b]);assert minimum>0
        eta=x*t/p;assert 0<eta<1 and 1-eta<t/(x*x)
        samples.append({'exponent':n,'t':t,'p':p,'anchor_eta':eta,'one_minus_eta':1-eta,'global_power_min':minimum,'complete_cells':len(curve)})
    return {'status':'UNIT_SUPREMUM_NOT_ATTAINED','J':x,'K':K,'t_max':t0,'zero_limit_cells':len(zero),'top_cells':len(top),
        'zero_limit_in_strict_class':False,'exact_supremum':'1','supremum_attained':False,'all_individual_curve_peaks_strictly_below_one':True,
        'sample_witnesses':samples}
