"""Lossless source,window,budget,cutoff and domain presentations."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/shifted-window-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE))
import record
FREEZE='cb0c80ba684aeafbbe07c2d8bd502cbf16fc2dafee7b17bde50d5424a8e8cedf'
STUDY='9329ec03334ef317023a7aeb772d349b38d5a3bbfa3b6e505418aa7050e9826d'
AUDIT='578150efbf312031c5d55c8ef7ab3d58bfc6364337fcebd90bb00c9adc3c7c37'
def flatten(row):
    out={}
    for k,v in row.items():
        if isinstance(v,list):
            assert len(v)==2;out[k+'_lower']=v[0];out[k+'_upper']=v[1]
        elif v is None and k.endswith('_interval'):out[k+'_lower']=None;out[k+'_upper']=None
        else:out[k]=v
    return out
def analyze():
    p=record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT;d=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json');assert a['status']=='PASS' and a['study_sha256']==STUDY and a['counts']==d['counts']
    qmap={q['query_id']:q for q in d['queries']};domains=sorted({q['source_domain_status'] for q in d['queries']});statuses=sorted(d['counts']['budget_statuses']);strata=[]
    for family in p['families']:
        for boundary in p['duration_boundaries_cycles']:
            for budget in p['relative_RMS_budgets']:
                for domain in domains:
                    rows=[r for r in d['decisions'] if r['family']==family and r['duration_boundary_cycles']==boundary and r['budget']==budget and qmap[r['query_id']]['source_domain_status']==domain];counts=Counter(r['status'] for r in rows)
                    strata.append({'family':family,'duration_boundary_cycles':boundary,'budget':budget,'source_domain_status':domain,'roles':len(rows),**{s:counts[s] for s in statuses}})
    # Every table has one fixed schema even where source fields are unavailable.
    def table(rows):
        flat=[flatten(r) for r in rows];keys=sorted({k for r in flat for k in r});return [{k:r.get(k) for k in keys} for r in flat]
    tables={'shifted-window-queries.csv':table(d['queries']),'shifted-window-windows.csv':table(d['windows']),'shifted-window-decisions.csv':table(d['decisions']),'shifted-window-thresholds.csv':table(d['thresholds']),'shifted-window-domains.csv':strata,'shifted-window-controls.csv':table(d['phase_controls'])};raw={}
    for name,rows in tables.items():
        f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);raw[name]=f.getvalue().encode()
    inside={q['query_id'] for q in d['queries'] if q['H_upper'] is not None and q['source_domain_status']=='computed_within_declared_1D_domain'}
    timing={}
    for family in ['HALF_INTEGER_LENGTH_SEQUENCE','CONTINUOUS_LENGTH_TAIL']:
        rows=[r for r in d['thresholds'] if r['family']==family and r['query_id'] in inside];assert len(rows)==72 and all(r['minimum_integer_units'] is not None for r in rows)
        timing[family]={'roles':72,'minimum_integer_units_histogram':dict(sorted(Counter(str(r['minimum_integer_units']) for r in rows).items())),'target_statuses':dict(sorted(Counter(r['target'] for r in rows).items())),'largest_sufficient_cycle_lower_boundary':str(max(Q(r['integer_cycle_lower_boundary']) for r in rows))}
    tail_at_one=[r for r in d['decisions'] if r['family']=='ALL_LONGER_REAL_LENGTHS_ALL_STARTS' and r['duration_boundary_cycles']=='1' and r['query_id'] in inside]
    result={'status':'PASS','version':record.VERSION,'scientific_pins':{'freeze.json':FREEZE,'results/study.json':STUDY,'results/audit.json':AUDIT},'counts':d['counts'],'inside_source_domain_timing':timing,'inside_source_domain_tail_at_one_cycle':dict(sorted(Counter(r['status'] for r in tail_at_one).items())),'CSV_rows':{n:len(v) for n,v in tables.items()},'CSV_cells':{n:sum(len(r) for r in v) for n,v in tables.items()},'CSV_sha256':{n:hashlib.sha256(v).hexdigest() for n,v in raw.items()},'actual_minimum_duration':False,'physical_validation':False,'limits':d['limits']}
    return result,raw
if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('--check',action='store_true');a=c.parse_args();d,raw=analyze()
    for n,b in raw.items():
        if a.check:assert (OUT/n).read_bytes()==b
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    path=OUT/'shifted-window-analysis.json'
    if a.check:assert path.read_bytes()==record.encoded(d)
    else:record.write(path,d)
    print({'status':'PASS','CSV_rows':d['CSV_rows'],'inside_source_domain_timing':d['inside_source_domain_timing']})
