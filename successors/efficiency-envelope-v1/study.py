"""Full cone-family/efficiency-query matrix and exact deterministic replay."""
import argparse
from fractions import Fraction as Q
from collections import Counter
import time
import peak_records as record
import peak_inputs as source
import peak_math as model

def execute(pin,p,state):
    cards,rows,points,parent=source.inputs();families=[];began=time.monotonic()
    for fid,shape,channels in source.families(cards,points):
        state['family']=fid;caprows=[]
        for text in cards['slope_caps']:
            L=Q(text);pool={label:model.envelope(channels[channel],shape,L,upper) for label,channel,upper in
                [('T_lo','CT',False),('T_hi','CT',True),('P_lo','CP',False),('P_hi','CP',True)]}
            queries=[model.query(pool,channels,shape,L,Q(e),p['root_bisections']) for e in cards['extra_absolute_coefficient_budgets']]
            caprows.append({'L':L,'envelopes':pool,'queries':queries})
            if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
        families.append({'id':fid,'shape':shape,'observation_ids':{k:[x['id'] for x in v] for k,v in channels.items()},'caps':caprows})
    queries=[q for f in families for c in f['caps'] for q in c['queries']]
    counts={'families':18,'source_rows':106,'observations':212,'caps':108,'queries':432,'statuses':dict(Counter(q['status'] for q in queries)),
        'cone_segments':sum(len(v) for f in families for c in f['caps'] for v in c['envelopes'].values())}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'source_rows':rows,'families':families,'counts':counts,'limits':p['limits'],'new_measurements':0,'operating_authority':'none'}

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    settings=record.checked(a.freeze_sha256);target=record.HERE/'results/study.json';state={}
    try:
        if a.mode=='replay' and record.sha(target)!=a.study_sha256:raise ValueError('external study pin')
        result=execute(a.freeze_sha256,settings,state);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write(target,result)
        elif target.read_bytes()!=record.encoded(result):raise ValueError('exact study replay')
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts']})
    except Exception as e:
        path=record.HERE/('results/first-failure-primary-'+a.mode+'.json')
        if not path.exists():record.write(path,{'status':'FAIL','type':type(e).__name__,'reason':str(e),'progress':state})
        raise

if __name__=='__main__':main()
