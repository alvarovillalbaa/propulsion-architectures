"""Preserved denominator and continuous unit-supremum certificate matrix."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import unit_records as record
import unit_model as model

def execute(pin,p,state):
    rows=[];source=record.cohort()
    for f,c,q,parent in source:
        state.update(family=f['id'],L=c['L'],epsilon=q['epsilon']);cert=None
        if parent['status']=='INCOMPATIBLE':status='SOURCE_INCOMPATIBLE'
        elif Q(parent['enclosure']['upper'])<1:status='RETAINED_STRICT_SUBUNIT_ENCLOSURE'
        else:
            assert Q(parent['enclosure']['upper'])==1 and f['shape']=='LIPSCHITZ'
            parts=model.anchor.bases(c['envelopes'],Q(q['epsilon']));cert=model.solve(parts,Q(c['L']),Q(parent['jobs'][0]['J']),p['sample_exponents']);status=cert['status']
        rows.append({k:parent[k] for k in ['family','shape','L','epsilon']}|{'parent_status':parent['status'],'parent_enclosure':parent['enclosure'],'status':status,'certificate':cert})
    counts={'queries':len(rows),'source_states':dict(Counter(parent['status'] for _,_,_,parent in source)),
        'statuses':dict(Counter(row['status'] for row in rows)),
        'unit_ceiling_targets':sum(parent['enclosure'] is not None and Q(parent['enclosure']['upper'])==1 for _,_,_,parent in source),
        'continuous_family_certificates':sum(row['status']=='UNIT_SUPREMUM_NOT_ATTAINED' for row in rows),
        'finite_sample_witnesses':sum(len((row['certificate'] or {}).get('sample_witnesses',[])) for row in rows)}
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
