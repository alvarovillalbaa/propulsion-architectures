"""Four positive-service floors on the complete unchanged source denominator."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import service_records as record
import service_model as model

def execute(pin,p,state):
    rows=[];began=time.monotonic()
    for f,c,q,parent in record.cohort():
        state.update(family=f['id'],L=c['L'],epsilon=q['epsilon']);cap=None;parts=None;L=Q(c['L'])
        if parent['status']!='SOURCE_INCOMPATIBLE':
            parts=model.anchor.bases(c['envelopes'],Q(q['epsilon']));cap=model.capacity(parts,f['shape'],L)
        views=[]
        for floor in p['service_floors']:
            sigma=Q(floor);witness=bound=enclosure=None
            if cap is None:status='SOURCE_INCOMPATIBLE'
            elif sigma>cap['maximum_service']:status='SERVICE_CAPACITY_EXCEEDED'
            else:
                status='POSITIVE_SERVICE_ENCLOSED';witness=model.solve(parts,f['shape'],L,cap['J'],sigma,Q(p['power_tolerance']))
                bound=model.universal(sigma,parts[-1][1]);lower=witness['efficiency_witness'];upper=min(Q(parent['parent_enclosure']['upper']),bound['upper']);assert 0<lower<=upper<1
                enclosure={'lower':lower,'upper':upper,'gap':upper-lower,'global_optimum_claimed':False}
            views.append({'sigma':floor,'status':status,'witness':witness,'universal_cap':bound,'enclosure':enclosure})
        rows.append({k:parent[k] for k in ['family','shape','L','epsilon']}|{'parent_status':parent['status'],'source_enclosure':parent['parent_enclosure'],'capacity':cap,'views':views})
        if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
    views=[v for row in rows for v in row['views']]
    counts={'source_queries':len(rows),'compatible_source_classes':sum(row['capacity'] is not None for row in rows),'service_floor_views':len(views),
        'view_statuses':dict(Counter(v['status'] for v in views)),
        'floor_statuses':{floor:dict(Counter(v['status'] for v in views if v['sigma']==floor)) for floor in p['service_floors']}}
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
