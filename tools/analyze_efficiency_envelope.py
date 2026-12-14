"""Complete query,envelope and peak-certificate tables."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/efficiency-envelope-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import peak_records as record
FREEZE='953340c56b035d29efed68daa41478dd1ac7805e762ea0c5069e776816ebfce7'
STATUSES=['INCOMPATIBLE','FINITE_PEAK_RANGE','UNBOUNDED_PEAK_SUPREMUM']
COLUMNS={
 'efficiency-envelope-queries.csv':['family','shape','cohort','L','epsilon','status','required_epsilon','minimum_peak_lower','minimum_peak_upper','maximum_peak_lower','maximum_peak_upper','pole_J','pole_thrust_upper','pole_power_lower','obstruction_channel','obstruction_from','obstruction_to'],
 'efficiency-envelope-cones.csv':['family','L','envelope','segment','J_lo','J_hi','slope','intercept','active_source'],
 'efficiency-envelope-peaks.csv':['family','L','epsilon','peak_side','lower','upper','witness_J','witness_value','witness_kind','interior_maxima','one_sided_limits','positive_cells']}

def outward(v,upper=False,places=10):
    x=Q(v);scale=10**places;y=x*scale;n=-((-y.numerator)//y.denominator) if upper else y.numerator//y.denominator
    return ('-' if n<0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    assert report['status']==audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json')
    tables={n:[] for n in COLUMNS};groups=[];examples=[]
    for f in report['families']:
        cohort=f['id'].split(':')[-1]
        for cap in f['caps']:
            for k,pieces in cap['envelopes'].items():
                for i,seg in enumerate(pieces):tables['efficiency-envelope-cones.csv'].append(dict(zip(COLUMNS['efficiency-envelope-cones.csv'],[f['id'],cap['L'],k,i,*seg])))
            for q in cap['queries']:
                lower=q.get('minimum_peak') or {};upper=q.get('maximum_peak') or {};pole=q.get('unbounded_witness') or {};obstruction=q.get('obstruction') or ['','','']
                tables['efficiency-envelope-queries.csv'].append(dict(zip(COLUMNS['efficiency-envelope-queries.csv'],[
                    f['id'],f['shape'],cohort,cap['L'],q['epsilon'],q['status'],q['required_epsilon'],lower.get('lower',''),lower.get('upper',''),
                    upper.get('lower',''),upper.get('upper',''),pole.get('J',''),pole.get('thrust_upper',''),pole.get('power_lower',''),*obstruction])))
                for side,peak in [('minimum',lower),('maximum',upper)]:
                    if not peak:continue
                    witness=peak['witness'] or {}
                    tables['efficiency-envelope-peaks.csv'].append(dict(zip(COLUMNS['efficiency-envelope-peaks.csv'],[
                        f['id'],cap['L'],q['epsilon'],side,peak['lower'],peak['upper'],witness.get('J',''),witness.get('value',''),witness.get('kind',''),peak['interior_maxima'],peak['one_sided_limits'],peak['positive_cells']])))
                if q['status']=='FINITE_PEAK_RANGE' and Q(upper['lower'])>1:
                    examples.append({'family':f['id'],'L':cap['L'],'epsilon':q['epsilon'],
                        'minimum_peak_lower_outward':outward(lower['lower']),'minimum_peak_upper_outward':outward(lower['upper'],True),
                        'maximum_peak_lower_outward':outward(upper['lower']),'maximum_peak_upper_outward':outward(upper['upper'],True)})
    for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ']:
        for cohort in ['LOW','HIGH','POOLED']:
            rows=[r for r in tables['efficiency-envelope-queries.csv'] if r['shape']==shape and r['cohort']==cohort];counts=Counter(r['status'] for r in rows)
            groups.append({'shape':shape,'cohort':cohort,'queries':len(rows),'statuses':{s:counts[s] for s in STATUSES}})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    result={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'finite_queries_with_above_one_admissible_peak':len(examples),
        'above_one_examples':examples,'CSV':{n:{'sha256':__import__('hashlib').sha256(raw).hexdigest(),'data_rows':len(tables[n])} for n,raw in payloads.items()},
        'conditional_curve_class_only':True,'unbounded_is_not_physical_efficiency':True,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return result,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['efficiency-envelope-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','groups':analysis['groups'],'finite_above_one':analysis['finite_queries_with_above_one_admissible_peak'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
