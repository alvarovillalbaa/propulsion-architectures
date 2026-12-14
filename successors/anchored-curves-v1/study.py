"""Complete fixed-point extension matrix and exact deterministic replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import anchor_records as record
import anchor_model as model

def execute(pin,p,state):
    parent=record.load(record.PARENT/'results/study.json');source=record.load(record.PEAK/'results/study.json')
    prior=iter(parent['queries']);rows=[];began=time.monotonic()
    for f in source['families']:
        for c in f['caps']:
            for q in c['queries']:
                old=next(prior);state.update(family=f['id'],L=c['L'],epsilon=q['epsilon']);jobs=[];enclosure=None
                if q['status']!='INCOMPATIBLE':
                    parts=model.bases(c['envelopes'],Q(q['epsilon']))
                    jobs=[model.solve(parts,f['shape'],Q(c['L']),seed,Q(p['power_tolerance'])) for seed in model.seeds(parts,old)]
                    best=max(range(3),key=lambda i:jobs[i]['eta_witness']);low=jobs[best]['eta_witness'];upper=Q(old['coupled']['supremum_upper']);gap=upper-low
                    assert Q(old['coupled']['supremum_lower'])<=low<=upper
                    enclosure={'lower':low,'upper':upper,'gap':gap,'best_job':best,
                        'status':'ENCLOSED_WITHIN_DECLARED_GAP' if gap<=Q(p['resolution_gap']) else 'ENCLOSED_UNRESOLVED_GAP'}
                rows.append({'family':f['id'],'shape':f['shape'],'L':c['L'],'epsilon':q['epsilon'],'parent_status':q['status'],
                    'status':'COMPATIBLE' if enclosure else 'INCOMPATIBLE','jobs':jobs,'enclosure':enclosure})
                if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
    old={(q['family'],q['L'],q['epsilon']):q for q in parent['queries']};compatible=[q for q in rows if q['enclosure']]
    counts={'queries':len(rows),'incompatible':len(rows)-len(compatible),'compatible':len(compatible),'anchor_jobs':sum(len(q['jobs']) for q in compatible),
        'proposal_statuses':dict(Counter(j['proposal_status'] for q in compatible for j in q['jobs'])),
        'local_relaxation_proposals_extendable':sum(q['jobs'][0]['proposal_status']=='EXTENDABLE' for q in compatible),
        'strict_lower_bound_improvements':sum(q['enclosure']['lower']>Q(old[q['family'],q['L'],q['epsilon']]['coupled']['supremum_lower']) for q in compatible),
        'newly_resolved_parent_gaps':sum(q['enclosure']['status']=='ENCLOSED_WITHIN_DECLARED_GAP' and old[q['family'],q['L'],q['epsilon']]['coupled']['status']=='ENCLOSED_UNRESOLVED_GAP' for q in compatible),
        'gap_statuses':dict(Counter(q['enclosure']['status'] for q in compatible))}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'queries':rows,'counts':counts,'limits':p['limits'],'new_measurements':0,'operating_authority':'none'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');a=parser.parse_args()
    p=record.checked(a.freeze_sha256);target=record.HERE/'results/study.json';state={}
    try:
        if a.mode=='replay':assert record.sha(target)==a.study_sha256
        result=execute(a.freeze_sha256,p,state);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write(target,result)
        else:assert target.read_bytes()==record.encoded(result),'exact primary replay'
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts']})
    except Exception as e:
        fail=record.HERE/('results/first-failure-primary-'+a.mode+'.json')
        if not fail.exists():record.write(fail,{'status':'FAIL','type':type(e).__name__,'reason':str(e),'progress':state})
        raise

if __name__=='__main__':main()
