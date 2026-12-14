"""Whole-cycle convergence bound and sufficient integer horizons, exact rationals."""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
import record

def root(x,bits=128):
    if x<0: raise ValueError('nonnegative root')
    S=1<<bits; n=isqrt(x.numerator*S*S//x.denominator); a=F(n,S)
    return [a,a if a*a==x else F(n+1,S)]
def atan(x,terms):
    if not 0<x<1 or terms<1: raise ValueError('atan range/terms')
    s=F(0)
    for j in range(terms): s+=(-1)**j*x**(2*j+1)/(2*j+1)
    tail=(-1)**terms*x**(2*terms+1)/(2*terms+1)
    return [min(s,s+tail),max(s,s+tail)]
def pi_box(p):
    a,b=atan(F(1,2),p['primary_pi']['alternating_terms']),atan(F(1,3),p['primary_pi']['alternating_terms']);S=1<<p['scalar_bits']
    low,high=4*(a[0]+b[0]),4*(a[1]+b[1])
    x,y=low*S,high*S
    return [F(x.numerator//x.denominator,S),F(-(-y.numerator//y.denominator),S)]
def coefficient(P,S,nu2,ell,pi):
    if min(P,S,nu2,ell,pi)<=0 or nu2>=ell: raise ValueError('positive separated model')
    alpha=root(nu2/ell)[1]
    return (P*S/2+4*alpha*P*P/(1-nu2/ell))/(2*pi),alpha
def duration(nu2,cycles,pi):
    if not isinstance(cycles,int) or isinstance(cycles,bool) or cycles<1 or nu2<0: raise ValueError('positive integer cycles/nonnegative frequency')
    if nu2==0: return None
    lo,hi=root(nu2)
    if lo==0: lo=nu2/hi
    return [2*pi[0]*cycles/hi,2*pi[1]*cycles/lo]
def squared_window(limit,C,N):
    if not isinstance(N,int) or isinstance(N,bool) or N<1 or C<0: raise ValueError('positive integer window/nonnegative convergence coefficient')
    lo,hi=map(F,limit)
    if not 0<=lo<=hi: raise ValueError('ordered nonnegative parent norm')
    return [max(F(0),lo*lo-C/N),hi*hi+C/N]
def classify(sq,b):
    if b<0: raise ValueError('nonnegative budget')
    return 'FINITE_CYCLE_RMS_BUDGET_CERTIFIED' if sq[1]<=b*b else 'FINITE_CYCLE_RMS_BUDGET_REFUTED' if sq[0]>b*b else 'FINITE_CYCLE_RMS_BUDGET_UNRESOLVED'
def threshold(limit,C,b):
    lo,hi=map(F,limit);b2=b*b
    if hi*hi<b2:
        x=C/(b2-hi*hi); N=max(1,-(-x.numerator//x.denominator)); target='FINITE_CYCLE_RMS_BUDGET_CERTIFIED'
    elif lo*lo>b2:
        x=C/(lo*lo-b2); N=max(1,x.numerator//x.denominator+1);target='FINITE_CYCLE_RMS_BUDGET_REFUTED'
    else:
        return {'status':'NO_FINITE_THRESHOLD_FROM_PARENT_ENCLOSURE','minimum_sufficient_cycles':None,'target':None,'previous_cycles_status':None}
    if classify(squared_window(limit,C,N),b)!=target: raise ValueError('integer horizon not sufficient')
    prev=classify(squared_window(limit,C,N-1),b) if N>1 else None
    if prev==target: raise ValueError('integer horizon not minimal for registered enclosure')
    return {'status':'ALL_LATER_INTEGER_WINDOWS_GUARANTEED','minimum_sufficient_cycles':N,'target':target,'previous_cycles_status':prev}

def execute(p):
    old,dyn=record.parents();operators={v['operator_id']:v for v in dyn['operators']};pi=pi_box(p)
    previous={(v['query_id'],v['budget']):v['status'] for v in old['decisions']};queries=[];windows=[];decisions=[];thresholds=[]
    for q in old['queries']:
        nu2=F(q['forcing_squared_s_minus2']); op=operators[q['operator_id']];ell=F(op['continuum_squared_frequency_interval_s_minus2'][0])
        row={k:q[k] for k in ['query_id','view','case','rpm','operator_id','source_domain_status','forcing_order','forcing_squared_s_minus2']}
        row.update(parent_status=q['status'],status=q['status'],accepted_particular_interval=q['accepted_particular_interval'],accepted_onset_interval=q['onset_component_interval'],accepted_long_time_RMS_interval=q['rms_interval'],continuum_squared_frequency_interval_s_minus2=op['continuum_squared_frequency_interval_s_minus2'],convergence_coefficient_upper=None,frequency_ratio_upper=None)
        if q['rms_interval'] is not None:
            if not 0<nu2<ell: raise ValueError('accepted spectral domain')
            C,alpha=coefficient(F(q['accepted_particular_interval'][1]),F(q['onset_component_interval'][1]),nu2,ell,pi[0]);row.update(status='CONDITIONAL_FINITE_CYCLE_BOUND',convergence_coefficient_upper=C,frequency_ratio_upper=alpha)
        queries.append(row)
        for N in p['forcing_cycles']:
            w={'window_id':len(windows),'query_id':q['query_id'],'cycles':N,'status':row['status'],'window_duration_s_interval':duration(nu2,N,pi),'squared_error_from_long_time_upper':None,'squared_RMS_interval':None,'RMS_interval':None}
            if row['convergence_coefficient_upper'] is not None:
                sq=squared_window(q['rms_interval'],C,N);w.update(squared_error_from_long_time_upper=C/N,squared_RMS_interval=sq,RMS_interval=[root(sq[0])[0],root(sq[1])[1]])
            windows.append(w)
            for budget in p['relative_RMS_budgets']:
                decisions.append({'window_id':w['window_id'],'query_id':q['query_id'],'cycles':N,'budget':budget,'status':w['status'] if w['squared_RMS_interval'] is None else classify(w['squared_RMS_interval'],F(budget)),'accepted_infinite_status':previous[q['query_id'],budget]})
        for budget in p['relative_RMS_budgets']:
            v={'query_id':q['query_id'],'budget':budget,'accepted_infinite_status':previous[q['query_id'],budget]}
            v.update(threshold(q['rms_interval'],C,F(budget)) if row['convergence_coefficient_upper'] is not None else {'status':q['status'],'minimum_sufficient_cycles':None,'target':None,'previous_cycles_status':None})
            v['guaranteed_window_duration_s_interval']=duration(nu2,v['minimum_sufficient_cycles'],pi) if v['minimum_sufficient_cycles'] is not None else None
            thresholds.append(v)
    counts={'views':len(old['views']),'queries':len(queries),'windows':len(windows),'budget_roles':len(decisions),'threshold_roles':len(thresholds),'conditional_windows':sum(w['RMS_interval'] is not None for w in windows),'window_statuses':dict(Counter(w['status'] for w in windows)),'budget_statuses':dict(Counter(d['status'] for d in decisions)),'threshold_statuses':dict(Counter(t['status'] for t in thresholds))}
    groups=[{'cycles':N,'budget':b,'status':s,'roles':sum(d['cycles']==N and d['budget']==b and d['status']==s for d in decisions)} for N in p['forcing_cycles'] for b in p['relative_RMS_budgets'] for s in sorted({d['status'] for d in decisions})]
    if (len(windows),len(decisions),len(thresholds),counts['conditional_windows'])!=(936,2808,468,252): raise ValueError('complete finite horizon matrix')
    return {'version':record.VERSION,'status':'PASS','parent_pins':record.PINS,'pi_interval':pi,'views':old['views'],'queries':queries,'windows':windows,'decisions':decisions,'thresholds':thresholds,'groups':groups,'counts':counts,'units':p['units'],'limits':p['limits'],'global_whole_cycle_convergence_theorem':True,'actual_minimum_duration_identified':False,'new_measurements':0,'physical_validation':False,'operating_authority':'none'}
