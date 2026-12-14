"""Full admitted-view optimization matrix with exact logical cover replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import optimum_records as record
import optimum_model as model

def execute(pin,p,state):
    rows=[];covers=[];began=time.monotonic()
    for qi,(f,c,q,parent) in enumerate(record.cohort()):
        state.update(family=f['id'],L=c['L'],epsilon=q['epsilon']);parts=None;views=[]
        if parent['capacity'] is not None:parts=model.anchor.bases(c['envelopes'],Q(q['epsilon']))
        for si,prior in enumerate(parent['views']):
            obj=None;status=prior['status']
            if prior['enclosure']:
                obj,leaves=model.query(parts,f['shape'],Q(c['L']),Q(prior['sigma']),prior,p)
                obj['relaxation']['cover_offset']=len(covers);obj['relaxation']['cover_count']=len(leaves);covers.extend([[qi,si,*leaf] for leaf in leaves]);status=obj['enclosure']['status']
            views.append({'sigma':prior['sigma'],'parent_status':prior['status'],'parent_enclosure':prior['enclosure'],'status':status,'optimization':obj})
        rows.append({k:parent[k] for k in ['family','shape','L','epsilon','parent_status','source_enclosure','capacity']}|{'views':views})
        if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
    flat=[v for row in rows for v in row['views']];good=[v for v in flat if v['optimization']];raw=record.encoded(covers)
    counts={'source_queries':len(rows),'service_floor_views':len(flat),'optimized_admitted_views':len(good),'view_statuses':dict(Counter(v['status'] for v in flat)),
        'upper_cover_leaves':len(covers),'new_complete_anchor_witnesses':sum(v['optimization']['new_anchor'] is not None for v in good),
        'strict_lower_improvements':sum(Q(v['optimization']['enclosure']['lower'])>Q(v['parent_enclosure']['lower']) for v in good),
        'strict_upper_improvements':sum(Q(v['optimization']['enclosure']['upper'])<Q(v['parent_enclosure']['upper']) for v in good)}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'queries':rows,'counts':counts,'limits':p['limits'],'cover_payload_sha256':record.digest(raw),'cover_payload_bytes':len(raw),'new_measurements':0,'operating_authority':'none'},raw

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');a=parser.parse_args()
    p=record.checked(a.freeze_sha256);target=record.HERE/'results/study.json';data=record.HERE/'results/covers.json.gz';state={}
    try:
        if a.mode=='replay':assert record.sha(target)==a.study_sha256
        result,raw=execute(a.freeze_sha256,p,state);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write_covers(data,raw);record.write(target,result)
        else:assert target.read_bytes()==record.encoded(result) and record.read_covers(data)[0]==raw,'exact logical primary replay'
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts']})
    except Exception as e:
        fail=record.HERE/('results/first-failure-primary-'+a.mode+'.json')
        if not fail.exists():record.write(fail,{'status':'FAIL','type':type(e).__name__,'reason':str(e),'progress':state})
        raise

if __name__=='__main__':main()
