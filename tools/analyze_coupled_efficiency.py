"""All source queries,continuous covers,local duals and full-function witnesses."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/coupled-efficiency-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import coupled_records as record
FREEZE='0a489cac84e8aed22d3b4e7276d4de39f7be8fde8527401aeeecfb7599c07a91'
COLUMNS={
 'coupled-efficiency-queries.csv':['family','shape','cohort','L','epsilon','parent_status','status','minimum_peak_lower','minimum_peak_upper','relaxation_lower','relaxation_upper','supremum_lower','supremum_upper','gap_upper','gap_status','best_alpha','best_beta'],
 'coupled-efficiency-primals.csv':['family','L','epsilon','primal','alpha','beta','strict_power_floor','J','eta','complete_gate_cells'],
 'coupled-efficiency-covers.csv':['family','L','epsilon','base_cell','J_lo','J_hi','branch','relaxation_upper'],
 'coupled-efficiency-duals.csv':['family','L','epsilon','base_cell','J','kind','relaxation_lower']}

def outward(v,upper=False,places=10):
    x=Q(v)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json') and audit['summary']==report['counts']
    tables={n:[] for n in COLUMNS};groups=[];examples=[]
    for q in report['queries']:
        obj=q['coupled'] or {};minimum=obj.get('minimum_peak',{});relax=obj.get('relaxation',{});best=obj.get('primals',[{}])[obj.get('best_primal',0)]
        tables['coupled-efficiency-queries.csv'].append(dict(zip(COLUMNS['coupled-efficiency-queries.csv'],[
            q['family'],q['shape'],q['family'].split(':')[-1],q['L'],q['epsilon'],q['parent_status'],q['status'],minimum.get('lower',''),minimum.get('upper',''),
            relax.get('lower',''),relax.get('upper',''),obj.get('supremum_lower',''),obj.get('supremum_upper',''),obj.get('gap_upper',''),obj.get('status',''),best.get('alpha',''),best.get('beta','')])))
        if not obj:continue
        for i,primal in enumerate(obj['primals']):
            tables['coupled-efficiency-primals.csv'].append(dict(zip(COLUMNS['coupled-efficiency-primals.csv'],[
                q['family'],q['L'],q['epsilon'],i,*[primal[k] for k in ['alpha','beta','strict_power_floor','J','eta','complete_gate_cells']]])))
        for i,l,h,kind in relax['partition']:
            tables['coupled-efficiency-covers.csv'].append(dict(zip(COLUMNS['coupled-efficiency-covers.csv'],[q['family'],q['L'],q['epsilon'],i,l,h,kind,relax['upper']])))
        dual=relax['lower_dual']
        if dual:tables['coupled-efficiency-duals.csv'].append(dict(zip(COLUMNS['coupled-efficiency-duals.csv'],[
            q['family'],q['L'],q['epsilon'],dual['cell'],dual['J'],dual['kind'],relax['lower']])))
        examples.append({'family':q['family'],'L':q['L'],'epsilon':q['epsilon'],'status':obj['status'],
            'lower_outward':outward(obj['supremum_lower']),'upper_outward':outward(obj['supremum_upper'],True),'gap_outward':outward(obj['gap_upper'],True),'alpha':best['alpha'],'beta':best['beta']})
    for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ']:
        for cohort in ['LOW','HIGH','POOLED']:
            queries=[q for q in report['queries'] if q['shape']==shape and q['family'].endswith(':'+cohort)];good=[q['coupled'] for q in queries if q['coupled']]
            groups.append({'shape':shape,'cohort':cohort,'queries':len(queries),'incompatible':len(queries)-len(good),'compatible':len(good),
                'within_declared_gap':sum(q['status']=='ENCLOSED_WITHIN_DECLARED_GAP' for q in good),'unresolved_gap':sum(q['status']=='ENCLOSED_UNRESOLVED_GAP' for q in good),
                'upper_below_one':sum(Q(q['supremum_upper'])<1 for q in good)})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    parent=record.load(record.PEAK/'results/study.json')
    old=[q for f in parent['families'] for c in f['caps'] for q in c['queries']]
    result={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,
        'parent_unbounded_queries_now_finitely_enclosed':sum(q['status']=='UNBOUNDED_PEAK_SUPREMUM' for q in old),
        'parent_finite_above_one_queries_now_upper_at_most_one':sum(q['status']=='FINITE_PEAK_RANGE' and Q(q['maximum_peak']['lower'])>1 for q in old),
        'largest_gaps':sorted(examples,key=lambda x:Q(x['gap_outward']),reverse=True)[:6],
        'smallest_gaps':sorted(examples,key=lambda x:Q(x['gap_outward']))[:6],
        'CSV':{n:{'sha256':__import__('hashlib').sha256(raw).hexdigest(),'data_rows':len(tables[n])} for n,raw in payloads.items()},
        'exact_whole_curve_supremum_claimed':False,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return result,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['coupled-efficiency-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':analysis['counts'],'groups':analysis['groups'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
