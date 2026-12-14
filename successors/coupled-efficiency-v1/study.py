"""Full coupled-efficiency matrix and exact replay;exposed inputs remain exposed."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import coupled_records as record
import coupled_model as model

def execute(pin,p,state):
    source=record.load(record.PEAK/'results/study.json');admission=record.load(record.PARENT/'results/study.json')
    gates=iter(admission['queries']);rows=[];began=time.monotonic()
    for f in source['families']:
        for c in f['caps']:
            for q in c['queries']:
                state.update(family=f['id'],L=c['L'],epsilon=q['epsilon']);gate=next(gates)
                compatible=q['status']!='INCOMPATIBLE';coupled=None
                if compatible:
                    assert gate['quantifiers']['forall_T_exists_P']
                    coupled=model.query(model.base_cells(c['envelopes'],Q(q['epsilon'])),q['minimum_peak'],p)
                rows.append({'family':f['id'],'shape':f['shape'],'L':c['L'],'epsilon':q['epsilon'],'parent_status':q['status'],
                    'status':'COMPATIBLE' if compatible else 'INCOMPATIBLE','coupled':coupled})
                if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
    counts={'queries':len(rows),'incompatible':sum(q['status']=='INCOMPATIBLE' for q in rows),'compatible':sum(q['status']=='COMPATIBLE' for q in rows),
        'whole_curve_primals':sum(len(q['coupled']['primals']) for q in rows if q['coupled']),
        'gap_statuses':dict(Counter(q['coupled']['status'] for q in rows if q['coupled'])),
        'relaxation_upper_strictly_below_one':sum(q['coupled']['supremum_upper']<1 for q in rows if q['coupled'])}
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
