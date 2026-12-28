"""Uniform-in-start squared-RMS bounds and conservative timing thresholds."""
from fractions import Fraction as Q
from math import ceil

FIXED='FIXED_LENGTH_ALL_STARTS';TAIL='ALL_LONGER_REAL_LENGTHS_ALL_STARTS'
CERT='SHIFTED_RMS_BUDGET_CERTIFIED';REF='SHIFTED_RMS_BUDGET_REFUTED';OPEN='SHIFTED_RMS_BUDGET_UNRESOLVED'
def up(value,bits=128):
    value=Q(value);scale=1<<bits;return Q(ceil(value*scale),scale)
def coefficients(P,S,nu2,ell,bits=128):
    P,S,nu2,ell=map(Q,[P,S,nu2,ell])
    if min(P,S,nu2,ell)<=0 or nu2>=ell:raise ValueError('positive separated source')
    beta=nu2/ell;H=P*S+8*P*P/(1-beta)
    return up(H,bits),up(H+S*S,bits),beta
def envelope(limit,H,B,cycles,family,pi_lower):
    lo,hi=map(Q,limit);r,pi,H,B=map(Q,[cycles,pi_lower,H,B])
    if not 0<=lo<=hi or r<=0 or pi<=0 or not 0<H<=B or family not in [FIXED,TAIL]:raise ValueError('window domain')
    exact=family==FIXED and (2*r).denominator==1
    if exact:delta=H/(2*pi*r);factor=[Q(1),Q(1)];method='EXACT_HALF_CYCLE_REFERENCE'
    else:
        x=2*pi*r
        if x<=1:raise ValueError('registered denominator not positive')
        delta=B/(x-1);factor=[1-1/x,1+1/x];method='GENERAL_SINE_DENOMINATOR_BOUND'
    return {'squared_error_from_long_time_upper':delta,'reference_sine_mean_factor_interval':factor,'squared_RMS_interval':[max(Q(0),lo*lo-delta),hi*hi+delta],'method':method}
def classify(sq,budget):
    lo,hi=map(Q,sq);b=Q(budget)
    if not 0<=lo<=hi or b<0:raise ValueError('squared risk/budget domain')
    return CERT if hi<=b*b else REF if lo>b*b else OPEN
def margin(limit,budget):
    lo,hi=map(Q,limit);b=Q(budget)
    if not 0<=lo<=hi or b<0:raise ValueError('limit/budget domain')
    return (CERT,b*b-hi*hi) if hi*hi<b*b else (REF,lo*lo-b*b) if lo*lo>b*b else (None,None)
def horizon(limit,H,B,budget,family,pi_lower,period):
    target,m=margin(limit,budget);H,B,pi=map(Q,[H,B,pi_lower])
    if not 0<H<=B or pi<=0 or family not in ['HALF_INTEGER_LENGTH_SEQUENCE','CONTINUOUS_LENGTH_TAIL']:raise ValueError('horizon source/family')
    empty={'status':'NO_FINITE_THRESHOLD_FROM_PARENT_ENCLOSURE','target':None,'minimum_integer_units':None,'integer_cycle_lower_boundary':None,'previous_integer_units_status':None,'guaranteed_boundary_duration_s_interval':None,'real_cycle_cutoff':None,'real_cutoff_inclusive':None,'at_real_cutoff_status':None,'real_cutoff_duration_s_interval':None}
    if target is None:return empty
    if family=='HALF_INTEGER_LENGTH_SEQUENCE':
        ratio=H/(pi*m);N=max(1,ceil(ratio) if target==CERT else ratio.__floor__()+1);cycles=Q(N,2);kind=FIXED;cutoff=None
    else:
        cutoff=(1+B/m)/(2*pi);N=max(1,ceil(cutoff) if target==CERT else cutoff.__floor__()+1);cycles=Q(N);kind=TAIL
    status=classify(envelope(limit,H,B,cycles,kind,pi)['squared_RMS_interval'],budget)
    if status!=target:raise ValueError('sufficient integer horizon')
    previous=classify(envelope(limit,H,B,Q(N-1,2) if kind==FIXED else Q(N-1),kind,pi)['squared_RMS_interval'],budget) if N>1 else None
    if previous==target:raise ValueError('preceding integer unexpectedly sufficient')
    at=classify(envelope(limit,H,B,cutoff,TAIL,pi)['squared_RMS_interval'],budget) if cutoff is not None else None
    return {'status':'ALL_LATER_HALF_INTEGER_WINDOWS_GUARANTEED' if kind==FIXED else 'ALL_LONGER_REAL_WINDOWS_GUARANTEED','target':target,'minimum_integer_units':N,'integer_cycle_lower_boundary':cycles,'previous_integer_units_status':previous,'guaranteed_boundary_duration_s_interval':[cycles*Q(v) for v in period],'real_cycle_cutoff':cutoff,'real_cutoff_inclusive':target==CERT if cutoff is not None else None,'at_real_cutoff_status':at,'real_cutoff_duration_s_interval':[cutoff*Q(v) for v in period] if cutoff is not None else None}
def phase_controls(pi_interval):
    lo,hi=map(Q,pi_interval);base=Q(5,9);gap=[Q(32,27)/hi,Q(32,27)/lo]
    return [{'mode_ratio':'2','start_cycles':'0','duration_cycles':'1/4','squared_RMS_interval':[base-gap[1],base-gap[0]],'long_time_squared_RMS':base,'relation':'STRICTLY_BELOW_LIMIT'},
            {'mode_ratio':'2','start_cycles':'1/4','duration_cycles':'1/4','squared_RMS_interval':[base+gap[0],base+gap[1]],'long_time_squared_RMS':base,'relation':'STRICTLY_ABOVE_LIMIT'}]
