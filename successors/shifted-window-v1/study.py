"""Complete unchanged beam cohort with both shifted-window quantifiers."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import kernel
import record

def execute(p,pin):
    began=time.monotonic();old=record.parent(p);pi=old['pi_interval'];periods={w['query_id']:w['window_duration_s_interval'] for w in old['windows'] if w['cycles']==1};previous={(t['query_id'],t['budget']):t['accepted_infinite_status'] for t in old['thresholds']};queries=[];windows=[];decisions=[];thresholds=[]
    for source in old['queries']:
        q={k:source[k] for k in ['query_id','view','case','rpm','operator_id','source_domain_status','forcing_order','forcing_squared_s_minus2','accepted_particular_interval','accepted_onset_interval','accepted_long_time_RMS_interval','continuum_squared_frequency_interval_s_minus2']}
        q.update(accepted_parent_query_sha256=record.digest(source),accepted_parent_status=source['status'],period_s_interval=periods[source['query_id']],H_upper=None,B_upper=None,beta_upper=None)
        conditional=source['accepted_long_time_RMS_interval'] is not None
        if conditional:
            H,B,beta=kernel.coefficients(source['accepted_particular_interval'][1],source['accepted_onset_interval'][1],source['forcing_squared_s_minus2'],source['continuum_squared_frequency_interval_s_minus2'][0],p['coefficient_bits']);q.update(H_upper=H,B_upper=B,beta_upper=beta)
        queries.append(q)
        for family in p['families']:
            for boundary in p['duration_boundaries_cycles']:
                c=Q(boundary);w={'window_id':len(windows),'query_id':q['query_id'],'family':family,'duration_boundary_cycles':boundary,'duration_semantics':'EXACT_MODEL_LENGTH' if family==kernel.FIXED else 'MODEL_LOWER_BOUND_ONLY','boundary_duration_s_interval':[c*Q(v) for v in q['period_s_interval']] if q['period_s_interval'] is not None else None,'status':'CONDITIONAL_SHIFTED_WINDOW_BOUND' if conditional else q['accepted_parent_status'],'method':None,'reference_sine_mean_factor_interval':None,'squared_error_from_long_time_upper':None,'squared_RMS_interval':None}
                if conditional:w.update(kernel.envelope(q['accepted_long_time_RMS_interval'],H,B,c,family,pi[0]))
                windows.append(w)
                for budget in p['relative_RMS_budgets']:decisions.append({'window_id':w['window_id'],'query_id':q['query_id'],'family':family,'duration_boundary_cycles':boundary,'budget':budget,'accepted_infinite_status':previous[q['query_id'],budget],'status':kernel.classify(w['squared_RMS_interval'],budget) if conditional else q['accepted_parent_status']})
        for family in ['HALF_INTEGER_LENGTH_SEQUENCE','CONTINUOUS_LENGTH_TAIL']:
            for budget in p['relative_RMS_budgets']:
                card={'query_id':q['query_id'],'family':family,'budget':budget,'accepted_infinite_status':previous[q['query_id'],budget]}
                if conditional:card.update(kernel.horizon(q['accepted_long_time_RMS_interval'],H,B,budget,family,pi[0],q['period_s_interval']))
                else:card.update({'status':q['accepted_parent_status'],'target':None,'minimum_integer_units':None,'integer_cycle_lower_boundary':None,'previous_integer_units_status':None,'guaranteed_boundary_duration_s_interval':None,'real_cycle_cutoff':None,'real_cutoff_inclusive':None,'at_real_cutoff_status':None,'real_cutoff_duration_s_interval':None})
                thresholds.append(card)
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('primary phase cap')
    counts={'views':len(old['views']),'queries':len(queries),'conditional_queries':sum(q['H_upper'] is not None for q in queries),'windows':len(windows),'conditional_windows':sum(w['squared_RMS_interval'] is not None for w in windows),'budget_roles':len(decisions),'threshold_roles':len(thresholds),'window_statuses':dict(sorted(Counter(w['status'] for w in windows).items())),'budget_statuses':dict(sorted(Counter(d['status'] for d in decisions).items())),'threshold_statuses':dict(sorted(Counter(t['status'] for t in thresholds).items()))}
    if [counts[k] for k in p['cohort']]!=list(p['cohort'].values()):raise ValueError('complete registered cohort')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'sources':p['sources'],'pi_interval':pi,'views':old['views'],'queries':queries,'windows':windows,'decisions':decisions,'thresholds':thresholds,'phase_controls':kernel.phase_controls(pi),'counts':counts,'all_nonnegative_observation_starts_covered':True,'continuous_unbounded_duration_tails_covered':True,'initial_state_varied':False,'phase_grid_used_as_universal_proof':False,'units':p['units'],'limits':p['limits'],'new_measurements':0,'physical_validation':False}

if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('action',choices=['capture','replay']);c.add_argument('--freeze-sha256',required=True);c.add_argument('--study-sha256');a=c.parse_args();p=record.checked(a.freeze_sha256);d=execute(p,a.freeze_sha256);path=record.STAGE/'results/study.json'
    if a.action=='capture':record.write(path,d)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(d):raise ValueError('strict primary replay')
    print({'status':'PASS','study_sha256':record.sha(path),'counts':d['counts']})
