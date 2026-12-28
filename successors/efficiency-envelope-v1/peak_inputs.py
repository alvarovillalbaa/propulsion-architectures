"""Pinned old source parsing routes; no new bodies or network access."""
from pathlib import Path
import sys
import peak_records as record

PARENT=record.OWNER/'successors/curve-compatibility-v1';RAW=PARENT.parent/'advancing-propeller-v1'
def inputs(independent=False):
    binding=record.load(record.HERE/'source-binding.json')
    for n,k in [('freeze.json','parent_freeze_sha256'),('results/study.json','parent_study_sha256'),('results/audit.json','parent_audit_sha256')]:
        if record.sha(PARENT/n)!=binding[k]:raise ValueError('parent pin')
    parent=record.load(PARENT/'results/study.json');audit=record.load(PARENT/'results/audit.json');cards=record.load(PARENT/'inputs.json')
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(PARENT/'results/study.json')
    if independent:
        sys.path.insert(0,str(PARENT));old=record.module('_peak_old_source_audit',PARENT/'audit.py')
        assert Path(sys.modules['record'].__file__).resolve()==PARENT/'record.py'
        rows,points=old.read_sources(cards)
    else:
        old=record.module('_peak_old_source_parser',PARENT/'model.py');rows=[];points=[]
        for pair in cards['pairs']:
            for run in pair['runs']:
                r,p=old.parse((RAW/'raw'/(run+'.txt')).read_bytes(),run,pair['id']);rows+=r;points+=p
    assert len(rows)==106 and len(points)==212 and record.pack(rows)==parent['rows'] and record.pack(points)==parent['observations']
    assert all(p['upper']>0 for p in points if p['channel']=='CP')
    return cards,rows,points,parent

def families(cards,points):
    for pair in cards['pairs']:
        for shape in cards['shape_families']:
            for cohort in cards['cohorts']:
                runs=pair['runs'] if cohort=='POOLED' else [pair['runs'][0 if cohort=='LOW' else 1]]
                yield ':'.join([pair['id'],shape,cohort]),shape,{k:sorted([p for p in points if p['run'] in runs and p['channel']==k],key=lambda x:(x['x'],x['id'])) for k in ['CT','CP']}
