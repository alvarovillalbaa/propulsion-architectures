"""Independent coefficient algebra,window arithmetic and searched timing gates."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import record
FIXED='FIXED_LENGTH_ALL_STARTS';TAIL='ALL_LONGER_REAL_LENGTHS_ALL_STARTS'
CERT='SHIFTED_RMS_BUDGET_CERTIFIED';REF='SHIFTED_RMS_BUDGET_REFUTED';OPEN='SHIFTED_RMS_BUDGET_UNRESOLVED'
def require(ok,message):
    if not ok:raise ValueError(message)
def ceiling_grid(value,bits):
    n,d=value.numerator*(2**bits),value.denominator;q,r=divmod(n,d);return Q(q+int(r>0),2**bits)
def rebuilt_coefficients(P,S,nu2,ell,bits):
    P,S,nu2,ell=map(Q,[P,S,nu2,ell]);require(P>0 and S>0 and 0<nu2<ell,'source separation')
    h=P*S+8*P*P*ell/(ell-nu2)
    return ceiling_grid(h,bits),ceiling_grid(h+S*S,bits),nu2/ell
def bound(limit,H,B,r,family,pi):
    lo,hi=map(Q,limit);r,pi=Q(r),Q(pi);exact=family==FIXED and (2*r).denominator==1
    require(0<=lo<=hi and r>0 and pi>0 and 0<H<=B and family in [FIXED,TAIL],'audit bound domains')
    x=2*pi*r
    if exact:delta=H/x;factors=[Q(1),Q(1)];method='EXACT_HALF_CYCLE_REFERENCE'
    else:
        require(x>1,'positive reference denominator');delta=B/(x-1);factors=[(x-1)/x,(x+1)/x];method='GENERAL_SINE_DENOMINATOR_BOUND'
    return {'squared_error_from_long_time_upper':delta,'reference_sine_mean_factor_interval':factors,'squared_RMS_interval':[max(Q(0),lo*lo-delta),hi*hi+delta],'method':method}
def decide(interval,budget):
    lo,hi=map(Q,interval);b=Q(budget);require(0<=lo<=hi and b>=0,'audit decision domain')
    return CERT if hi<=b*b else REF if lo>b*b else OPEN
def searched_horizon(limit,H,B,budget,family,pi,period):
    lo,hi=map(Q,limit);b=Q(budget);target=CERT if hi*hi<b*b else REF if lo*lo>b*b else None
    empty={'status':'NO_FINITE_THRESHOLD_FROM_PARENT_ENCLOSURE','target':None,'minimum_integer_units':None,'integer_cycle_lower_boundary':None,'previous_integer_units_status':None,'guaranteed_boundary_duration_s_interval':None,'real_cycle_cutoff':None,'real_cutoff_inclusive':None,'at_real_cutoff_status':None,'real_cutoff_duration_s_interval':None}
    if target is None:return empty
    is_half=family=='HALF_INTEGER_LENGTH_SEQUENCE';kind=FIXED if is_half else TAIL
    def at(n):return decide(bound(limit,H,B,Q(n,2) if is_half else Q(n),kind,pi)['squared_RMS_interval'],b)
    upper=1
    while at(upper)!=target:upper*=2
    low=1
    while low<upper:
        middle=(low+upper)//2
        if at(middle)==target:upper=middle
        else:low=middle+1
    n=low;c=Q(n,2) if is_half else Q(n);previous=at(n-1) if n>1 else None;require(at(n)==target and previous!=target,'adjacent integer search')
    margin=b*b-hi*hi if target==CERT else lo*lo-b*b;cutoff=None if is_half else (B+margin)/(2*pi*margin)
    at_cutoff=decide(bound(limit,H,B,cutoff,TAIL,pi)['squared_RMS_interval'],b) if cutoff is not None else None
    require(at_cutoff==(CERT if target==CERT else OPEN) if cutoff is not None else True,'strict continuous endpoint')
    return {'status':'ALL_LATER_HALF_INTEGER_WINDOWS_GUARANTEED' if is_half else 'ALL_LONGER_REAL_WINDOWS_GUARANTEED','target':target,'minimum_integer_units':n,'integer_cycle_lower_boundary':c,'previous_integer_units_status':previous,'guaranteed_boundary_duration_s_interval':[c*Q(v) for v in period],'real_cycle_cutoff':cutoff,'real_cutoff_inclusive':target==CERT if cutoff is not None else None,'at_real_cutoff_status':at_cutoff,'real_cutoff_duration_s_interval':[cutoff*Q(v) for v in period] if cutoff is not None else None}
def controls(pi):
    out=[]
    for start,sign in [('0',-1),('1/4',1)]:
        # Direct exact integrals:reference pi/4;error5*pi/36 +/-8/27.
        values=[(5*Q(v)/36+sign*Q(8,27))/(Q(v)/4) for v in pi]
        out.append({'mode_ratio':'2','start_cycles':start,'duration_cycles':'1/4','squared_RMS_interval':[min(values),max(values)],'long_time_squared_RMS':Q(5,9),'relation':'STRICTLY_BELOW_LIMIT' if sign<0 else 'STRICTLY_ABOVE_LIMIT'})
    return out
def verify(d,pin,study_pin):
    began=time.monotonic();p=record.checked(pin);old=record.parent(p);pi=list(map(Q,old['pi_interval']));require(3<pi[0]<=pi[1]<Q(22,7),'accepted pi box')
    require(len(d['queries'])==156 and len(d['windows'])==2496 and len(d['decisions'])==7488 and len(d['thresholds'])==936,'complete scientific cohort')
    periods={w['query_id']:w['window_duration_s_interval'] for w in old['windows'] if w['cycles']==1};previous={(t['query_id'],t['budget']):t['accepted_infinite_status'] for t in old['thresholds']};queries=[];windows=[];decisions=[];thresholds=[]
    for source in old['queries']:
        q={k:source[k] for k in ['query_id','view','case','rpm','operator_id','source_domain_status','forcing_order','forcing_squared_s_minus2','accepted_particular_interval','accepted_onset_interval','accepted_long_time_RMS_interval','continuum_squared_frequency_interval_s_minus2']}
        q.update(accepted_parent_query_sha256=record.digest(source),accepted_parent_status=source['status'],period_s_interval=periods[source['query_id']],H_upper=None,B_upper=None,beta_upper=None)
        conditional=source['accepted_long_time_RMS_interval'] is not None
        if conditional:
            H,B,beta=rebuilt_coefficients(source['accepted_particular_interval'][1],source['accepted_onset_interval'][1],source['forcing_squared_s_minus2'],source['continuum_squared_frequency_interval_s_minus2'][0],p['coefficient_bits']);q.update(H_upper=H,B_upper=B,beta_upper=beta)
        require(d['queries'][len(queries)]==record.pack(q),'source identity/coefficient recipe:'+str(source['query_id']));queries.append(q)
        for family in p['families']:
            for boundary in p['duration_boundaries_cycles']:
                c=Q(boundary);w={'window_id':len(windows),'query_id':q['query_id'],'family':family,'duration_boundary_cycles':boundary,'duration_semantics':'EXACT_MODEL_LENGTH' if family==FIXED else 'MODEL_LOWER_BOUND_ONLY','boundary_duration_s_interval':[c*Q(v) for v in q['period_s_interval']] if q['period_s_interval'] is not None else None,'status':'CONDITIONAL_SHIFTED_WINDOW_BOUND' if conditional else q['accepted_parent_status'],'method':None,'reference_sine_mean_factor_interval':None,'squared_error_from_long_time_upper':None,'squared_RMS_interval':None}
                if conditional:w.update(bound(q['accepted_long_time_RMS_interval'],H,B,c,family,pi[0]))
                require(d['windows'][len(windows)]==record.pack(w),'window quantifier/denominator:'+str(len(windows)));windows.append(w)
                for budget in p['relative_RMS_budgets']:
                    row={'window_id':w['window_id'],'query_id':q['query_id'],'family':family,'duration_boundary_cycles':boundary,'budget':budget,'accepted_infinite_status':previous[q['query_id'],budget],'status':decide(w['squared_RMS_interval'],budget) if conditional else q['accepted_parent_status']}
                    require(d['decisions'][len(decisions)]==row,'squared budget boundary:'+str(len(decisions)));decisions.append(row)
        for family in ['HALF_INTEGER_LENGTH_SEQUENCE','CONTINUOUS_LENGTH_TAIL']:
            for budget in p['relative_RMS_budgets']:
                card={'query_id':q['query_id'],'family':family,'budget':budget,'accepted_infinite_status':previous[q['query_id'],budget]}
                if conditional:card.update(searched_horizon(q['accepted_long_time_RMS_interval'],H,B,budget,family,pi[0],q['period_s_interval']))
                else:card.update({'status':q['accepted_parent_status'],'target':None,'minimum_integer_units':None,'integer_cycle_lower_boundary':None,'previous_integer_units_status':None,'guaranteed_boundary_duration_s_interval':None,'real_cycle_cutoff':None,'real_cutoff_inclusive':None,'at_real_cutoff_status':None,'real_cutoff_duration_s_interval':None})
                require(d['thresholds'][len(thresholds)]==record.pack(card),'integer/real timing threshold:'+str(len(thresholds)));thresholds.append(card)
        require(time.monotonic()-began<=p['phase_wall_seconds'],'audit phase cap')
    counts={'views':len(old['views']),'queries':len(queries),'conditional_queries':sum(q['H_upper'] is not None for q in queries),'windows':len(windows),'conditional_windows':sum(w['squared_RMS_interval'] is not None for w in windows),'budget_roles':len(decisions),'threshold_roles':len(thresholds),'window_statuses':dict(sorted(Counter(w['status'] for w in windows).items())),'budget_statuses':dict(sorted(Counter(row['status'] for row in decisions).items())),'threshold_statuses':dict(sorted(Counter(t['status'] for t in thresholds).items()))}
    expected={'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'sources':p['sources'],'pi_interval':old['pi_interval'],'views':old['views'],'queries':queries,'windows':windows,'decisions':decisions,'thresholds':thresholds,'phase_controls':controls(pi),'counts':counts,'all_nonnegative_observation_starts_covered':True,'continuous_unbounded_duration_tails_covered':True,'initial_state_varied':False,'phase_grid_used_as_universal_proof':False,'units':p['units'],'limits':p['limits'],'new_measurements':0,'physical_validation':False}
    require(d==record.pack(expected),'complete result/source/theory/limit')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_pin,'counts':counts,'independent_coefficient_pairs':42,'window_enclosures_rebuilt':2496,'squared_budget_decisions_rebuilt':7488,'timing_threshold_cards_rebuilt':936,'phase_controls_rebuilt_from_exact_integrals':2,'primary_imported':False,'old_norm_spectral_pi_and_period_proofs_reused':True,'shared_Fraction_source_IO_and_written_theory':True,'formal_proof_checker':False,'physical_validation':False,'new_measurements':0}
if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('action',choices=['capture','replay']);c.add_argument('--freeze-sha256',required=True);c.add_argument('--study-sha256',required=True);c.add_argument('--audit-sha256');a=c.parse_args();sp=record.STAGE/'results/study.json';path=record.STAGE/'results/audit.json';require(record.sha(sp)==a.study_sha256,'external study pin');d=verify(record.load(sp),a.freeze_sha256,a.study_sha256)
    if a.action=='capture':record.write(path,d)
    else:require(record.sha(path)==a.audit_sha256 and path.read_bytes()==record.encoded(d),'strict audit replay')
    print({'status':'PASS','audit_sha256':record.sha(path),'counts':d['counts']})
