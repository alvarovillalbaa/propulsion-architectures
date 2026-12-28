"""Complete finite-cycle windows, scalar bounds and sufficient horizon tables."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/finite-cycle-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));import record

def checked():
    pins=record.load(OUT/'finite-cycle-pins.json')
    for n,h in pins.items():
        if record.sha(STAGE/n)!=h:raise ValueError('scientific identity:'+n)
    p=record.checked(pins['freeze.json']);d=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json')
    if d['status']!=a['status'] or d['status']!='PASS' or a['study_sha256']!=pins['results/study.json'] or a['counts']!=d['counts']:raise ValueError('accepted study/audit identity')
    return pins,p,d,a
def csv_bytes(rows):
    fields=list(dict.fromkeys(k for r in rows for k in r));stream=io.StringIO(newline='');w=csv.DictWriter(stream,fields,lineterminator='\n');w.writeheader();w.writerows(rows);return stream.getvalue().encode()
def compressed(raw):
    stream=io.BytesIO()
    with gzip.GzipFile(filename='',fileobj=stream,mode='wb',mtime=0) as f:f.write(raw)
    return stream.getvalue()
def interval(row,key):return row[key] if row[key] is not None else ['','']
def analyze():
    pins,p,d,a=checked();queries=[];windows=[];thresholds=[];byid={q['query_id']:q for q in d['queries']}
    for q in d['queries']:
        r={k:q[k] for k in ['query_id','view','case','rpm','operator_id','source_domain_status','forcing_order','forcing_squared_s_minus2','parent_status','status','convergence_coefficient_upper','frequency_ratio_upper']}
        for key in ['accepted_particular_interval','accepted_onset_interval','accepted_long_time_RMS_interval','continuum_squared_frequency_interval_s_minus2']:
            lo,hi=interval(q,key);r[key+'_lower']=lo;r[key+'_upper']=hi
        queries.append(r)
    for w in d['windows']:
        q=byid[w['query_id']];r={k:w[k] for k in ['window_id','query_id','cycles','status','squared_error_from_long_time_upper']};r.update(case=q['case'],rpm=q['rpm'],forcing_order=q['forcing_order'],source_domain_status=q['source_domain_status'])
        for key in ['window_duration_s_interval','squared_RMS_interval','RMS_interval']:
            lo,hi=interval(w,key);r[key+'_lower']=lo;r[key+'_upper']=hi
        windows.append(r)
    for t in d['thresholds']:
        q=byid[t['query_id']];r={k:t[k] for k in ['query_id','budget','accepted_infinite_status','status','minimum_sufficient_cycles','target','previous_cycles_status']};r.update(case=q['case'],rpm=q['rpm'],forcing_order=q['forcing_order'],source_domain_status=q['source_domain_status'])
        lo,hi=interval(t,'guaranteed_window_duration_s_interval');r.update(duration_lower_s=lo,duration_upper_s=hi);thresholds.append(r)
    tables={'finite-cycle-views.csv':d['views'],'finite-cycle-queries.csv.gz':queries,'finite-cycle-windows.csv.gz':windows,'finite-cycle-decisions.csv.gz':d['decisions'],'finite-cycle-thresholds.csv.gz':thresholds,'finite-cycle-groups.csv':d['groups']}
    metadata={};payloads={}
    for n,rows in tables.items():
        raw=csv_bytes(rows)
        if len(raw)>33554432:raise ValueError('32MiB logical CSV cap')
        body=compressed(raw) if n.endswith('.gz') else raw;payloads[n]=body
        metadata[n]={'rows':len(rows),'cells':sum(len(r) for r in rows),'canonical_bytes':len(raw),'canonical_sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()}
    first=next(q for q in d['queries'] if q['convergence_coefficient_upper'] is not None);extra=[t for t in d['thresholds'] if t['minimum_sufficient_cycles'] is not None and t['minimum_sufficient_cycles']>1]
    dist=Counter(t['minimum_sufficient_cycles'] for t in d['thresholds'] if t['minimum_sufficient_cycles'] is not None)
    result={'version':record.VERSION,'status':'PASS','scientific_pins':pins,'counts':d['counts'],'groups':d['groups'],'threshold_distribution':[{'cycles':n,'roles':v} for n,v in sorted(dist.items())],'all_thresholds_above_one_cycle':extra,'worked_example_selection':'First parent-ordered conditional query;all six windows and three budgets retained. Exposed-case illustration,not new confirmation.','worked_example_query':first,'worked_example_windows':[w for w in d['windows'] if w['query_id']==first['query_id']],'worked_example_decisions':[v for v in d['decisions'] if v['query_id']==first['query_id']],'CSV':metadata,'CSV_rows':sum(v['rows'] for v in metadata.values()),'CSV_cells':sum(v['cells'] for v in metadata.values()),'new_beam_solve':False,'physical_validation':False,'new_measurements':0,'units':p['units'],'limits':p['limits']}
    return result,payloads

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--check',action='store_true');a=cli.parse_args();r,payloads=analyze();payloads['finite-cycle-analysis.json']=record.encoded(r)
    for n,raw in payloads.items():
        if a.check:
            if (OUT/n).read_bytes()!=raw:raise ValueError('analysis readback:'+n)
        else:
            with (OUT/n).open('xb') as f:f.write(raw)
    print({'status':'PASS','tables':len(r['CSV']),'CSV_rows':r['CSV_rows'],'CSV_cells':r['CSV_cells']})
