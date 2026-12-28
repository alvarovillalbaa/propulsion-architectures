"""Separate scalar series/Newton arithmetic and searched integer-horizon audit."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
import sys
import record

def need(ok,message):
    if not ok: raise ValueError(message)
def newton_root(x,bits=128):
    need(x>=0,'nonnegative root');scale=1<<bits;n=x.numerator*scale*scale//x.denominator
    if not n: k=0
    else:
        k=1<<((n.bit_length()+1)//2)
        while True:
            nxt=(k+n//k)//2
            if nxt>=k:break
            k=nxt
    need(k*k<=n<(k+1)*(k+1),'integer Newton certificate')
    low=F(k,scale);return [low,low if low*low==x else F(k+1,scale)]
def alternating_atan(z,n):
    term=z;total=F(0)
    for j in range(n):total+=term/(2*j+1);term=-term*z*z
    other=total+term/(2*n+1)
    return min(total,other),max(total,other)
def independent_pi(p):
    a,b=alternating_atan(F(1,5),p['audit_pi']['alternating_terms']),alternating_atan(F(1,239),p['audit_pi']['alternating_terms'])
    lower,upper=16*a[0]-4*b[1],16*a[1]-4*b[0];S=1<<p['scalar_bits'];l,h=lower*S,upper*S
    return [F(l.numerator//l.denominator,S),F(-(-h.numerator//h.denominator),S)]
def coefficient(P,S,nu2,ell,pi):
    need(0<nu2<ell and min(P,S,pi)>0,'positive accepted separated inputs')
    alpha=newton_root(nu2/ell)[1];gap=ell-nu2
    return P*(S*gap+8*alpha*P*ell)/(4*pi*gap),alpha
def window(limit,C,N):
    lower,upper=map(F,limit)
    return [max(F(0),(N*lower*lower-C)/N),(N*upper*upper+C)/N]
def decision(sq,b):
    return 'FINITE_CYCLE_RMS_BUDGET_REFUTED' if sq[0]>b*b else 'FINITE_CYCLE_RMS_BUDGET_CERTIFIED' if sq[1]<=b*b else 'FINITE_CYCLE_RMS_BUDGET_UNRESOLVED'
def time_box(nu2,N,pi):
    if not nu2:return None
    a,b=newton_root(nu2)
    if a==0:a=nu2/b
    return [2*N*pi[0]/b,2*N*pi[1]/a]
def searched_threshold(limit,C,b):
    lo,hi=map(F,limit)
    if hi*hi<b*b:target='FINITE_CYCLE_RMS_BUDGET_CERTIFIED'
    elif lo*lo>b*b:target='FINITE_CYCLE_RMS_BUDGET_REFUTED'
    else:return {'status':'NO_FINITE_THRESHOLD_FROM_PARENT_ENCLOSURE','minimum_sufficient_cycles':None,'target':None,'previous_cycles_status':None}
    def enough(n):return decision(window(limit,C,n),b)==target
    high=1
    while not enough(high):high*=2
    low=0
    while high-low>1:
        mid=(low+high)//2
        if enough(mid):high=mid
        else:low=mid
    prev=decision(window(limit,C,high-1),b) if high>1 else None
    need(enough(high) and prev!=target,'minimal sufficient bound integer')
    return {'status':'ALL_LATER_INTEGER_WINDOWS_GUARANTEED','minimum_sufficient_cycles':high,'target':target,'previous_cycles_status':prev}

def verify(report,pin,study_sha):
    p=record.checked(pin);old,dyn=record.parents();pi=independent_pi(p)
    need(not any(n in sys.modules for n in ['kernel','study']),'primary module imported')
    ops={q['operator_id']:q for q in dyn['operators']};before={(x['query_id'],x['budget']):x['status'] for x in old['decisions']}
    queries=[];windows=[];decisions=[];thresholds=[];coefficients=0;previous_checks=0
    for q in old['queries']:
        nu2=F(q['forcing_squared_s_minus2']);op=ops[q['operator_id']];ell=F(op['continuum_squared_frequency_interval_s_minus2'][0])
        row={k:q[k] for k in ['query_id','view','case','rpm','operator_id','source_domain_status','forcing_order','forcing_squared_s_minus2']}
        row.update(parent_status=q['status'],status=q['status'],accepted_particular_interval=q['accepted_particular_interval'],accepted_onset_interval=q['onset_component_interval'],accepted_long_time_RMS_interval=q['rms_interval'],continuum_squared_frequency_interval_s_minus2=op['continuum_squared_frequency_interval_s_minus2'],convergence_coefficient_upper=None,frequency_ratio_upper=None)
        if q['rms_interval'] is not None:
            C,alpha=coefficient(F(q['accepted_particular_interval'][1]),F(q['onset_component_interval'][1]),nu2,ell,pi[0]);row.update(status='CONDITIONAL_FINITE_CYCLE_BOUND',convergence_coefficient_upper=C,frequency_ratio_upper=alpha);coefficients+=1
        queries.append(row)
        for N in p['forcing_cycles']:
            w={'window_id':len(windows),'query_id':q['query_id'],'cycles':N,'status':row['status'],'window_duration_s_interval':time_box(nu2,N,pi),'squared_error_from_long_time_upper':None,'squared_RMS_interval':None,'RMS_interval':None}
            if row['convergence_coefficient_upper'] is not None:
                sq=window(q['rms_interval'],C,N);w.update(squared_error_from_long_time_upper=C/N,squared_RMS_interval=sq,RMS_interval=[newton_root(sq[0])[0],newton_root(sq[1])[1]])
            windows.append(w)
            for budget in p['relative_RMS_budgets']:decisions.append({'window_id':w['window_id'],'query_id':q['query_id'],'cycles':N,'budget':budget,'status':w['status'] if w['squared_RMS_interval'] is None else decision(w['squared_RMS_interval'],F(budget)),'accepted_infinite_status':before[q['query_id'],budget]})
        for budget in p['relative_RMS_budgets']:
            t={'query_id':q['query_id'],'budget':budget,'accepted_infinite_status':before[q['query_id'],budget]}
            t.update(searched_threshold(q['rms_interval'],C,F(budget)) if row['convergence_coefficient_upper'] is not None else {'status':q['status'],'minimum_sufficient_cycles':None,'target':None,'previous_cycles_status':None})
            n=t['minimum_sufficient_cycles'];previous_checks+=int(n is not None and n>1)
            t['guaranteed_window_duration_s_interval']=time_box(nu2,n,pi) if n is not None else None;thresholds.append(t)
    counts={'views':len(old['views']),'queries':len(queries),'windows':len(windows),'budget_roles':len(decisions),'threshold_roles':len(thresholds),'conditional_windows':sum(w['RMS_interval'] is not None for w in windows),'window_statuses':dict(Counter(w['status'] for w in windows)),'budget_statuses':dict(Counter(d['status'] for d in decisions)),'threshold_statuses':dict(Counter(t['status'] for t in thresholds))}
    groups=[{'cycles':N,'budget':b,'status':s,'roles':sum(d['cycles']==N and d['budget']==b and d['status']==s for d in decisions)} for N in p['forcing_cycles'] for b in p['relative_RMS_budgets'] for s in sorted({d['status'] for d in decisions})]
    expected={'version':record.VERSION,'status':'PASS','parent_pins':record.PINS,'pi_interval':pi,'views':old['views'],'queries':queries,'windows':windows,'decisions':decisions,'thresholds':thresholds,'groups':groups,'counts':counts,'units':p['units'],'limits':p['limits'],'global_whole_cycle_convergence_theorem':True,'actual_minimum_duration_identified':False,'new_measurements':0,'physical_validation':False,'operating_authority':'none','freeze_sha256':pin}
    need(report==record.pack(expected),'whole source/window/threshold/decision/claim report differs')
    need((coefficients,len(windows),len(decisions),len(thresholds))==(42,936,2808,468),'complete cohort dimensions')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'counts':counts,'independent_convergence_coefficients':42,'finite_window_enclosures_rebuilt':936,'exact_squared_budget_roles_rebuilt':2808,'integer_threshold_roles_rebuilt':468,'previous_integer_windows_checked':previous_checks,'primary_imported':False,'old_norm_and_continuum_proofs_reused':True,'new_beam_solve':False,'shared_Fraction_source_IO_and_written_theory':True,'formal_proof_checker':False,'physical_validation':False}

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('mode',choices=['capture','replay']);cli.add_argument('--freeze-sha256',required=True);cli.add_argument('--study-sha256',required=True);cli.add_argument('--audit-sha256');a=cli.parse_args()
    need(record.sha(record.HERE/'results/study.json')==a.study_sha256,'external study identity')
    if a.mode=='capture':record.write(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    r=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256,a.study_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,r)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(r):raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','audit_sha256':record.sha(path),'counts':r['counts']}))
