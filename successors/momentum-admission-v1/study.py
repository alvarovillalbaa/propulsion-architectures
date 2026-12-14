"""Frozen complete ideal-disk query matrix and exact replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import momentum_records as record
import momentum_model as model

PAIRS=[('T_lo','P_hi'),('T_hi','P_hi'),('T_lo','P_lo'),('T_hi','P_lo')]

def execute(pin,p,state):
    parent=record.load(record.PARENT/'results/study.json');rows=[];began=time.monotonic()
    for f in parent['families']:
        for c in f['caps']:
            for q in c['queries']:
                state.update(family=f['id'],L=c['L'],epsilon=q['epsilon']);jobs=[]
                compatible=q['status']!='INCOMPATIBLE'
                if compatible:
                    for tn,pn in PAIRS:
                        jobs.append({'T':tn,'P':pn,**model.solve(model.cells(c['envelopes'],Q(q['epsilon']),tn,pn),Q(p['shift_tolerance']))})
                gates=[j['base_gate']=='PASS' for j in jobs]
                rows.append({'family':f['id'],'shape':f['shape'],'L':c['L'],'epsilon':q['epsilon'],'parent_status':q['status'],
                    'status':'COMPATIBLE' if compatible else 'INCOMPATIBLE','jobs':jobs,
                    'quantifiers':{'exists_T_exists_P':gates[0],'forall_T_exists_P':gates[1],'forall_T_forall_P':gates[3]} if compatible else None})
                if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
    counts={'queries':len(rows),'incompatible':sum(q['status']=='INCOMPATIBLE' for q in rows),'compatible':sum(q['status']=='COMPATIBLE' for q in rows),
        'corner_jobs':sum(len(q['jobs']) for q in rows),'base_gates':dict(Counter(j['base_gate'] for q in rows for j in q['jobs'])),
        'repairs':dict(Counter(j['repair'] for q in rows for j in q['jobs']))}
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
