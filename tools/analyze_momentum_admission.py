"""Complete query,corner-discrepancy and continuous-support tables."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/momentum-admission-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import momentum_records as record
import momentum_audit as domain
FREEZE='ab26128029c133f695f557b613c3b1de779f0d07d4cdcbffd4629ae7bd63f1fe'
COLUMNS={
 'momentum-admission-queries.csv':['family','shape','cohort','L','epsilon','parent_status','status','exists_T_exists_P','forall_T_exists_P','forall_T_forall_P'],
 'momentum-admission-corners.csv':['family','L','epsilon','T','P','base_gate','delta_lower','delta_upper','source_upper_slack','repair','witness_cell','witness_J','witness_reason','complete_cells','bisections'],
 'momentum-admission-support.csv':['family','L','epsilon','T','P','cell','J_lo','J_hi','clipped_T_slope','clipped_T_intercept','P_slope','P_intercept','P_hi_slope','P_hi_intercept','delta_upper']}

def outward(v,upper=False,places=12):
    x=Q(v)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)

def analyze():
    p=record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json') and audit['summary']==report['counts']
    parent=record.load(record.PARENT/'results/study.json');pools={(f['id'],c['L']):c['envelopes'] for f in parent['families'] for c in f['caps']}
    tables={n:[] for n in COLUMNS};groups=[];pairgroups=[];largest=[]
    for q in report['queries']:
        quant=q['quantifiers'] or {};cohort=q['family'].split(':')[-1]
        tables['momentum-admission-queries.csv'].append(dict(zip(COLUMNS['momentum-admission-queries.csv'],[
            q['family'],q['shape'],cohort,q['L'],q['epsilon'],q['parent_status'],q['status'],*[quant.get(k,'') for k in ['exists_T_exists_P','forall_T_exists_P','forall_T_forall_P']]])))
        for j in q['jobs']:
            w=j['lower_witness'] or {}
            tables['momentum-admission-corners.csv'].append(dict(zip(COLUMNS['momentum-admission-corners.csv'],[
                q['family'],q['L'],q['epsilon'],j['T'],j['P'],j['base_gate'],j['delta_lower'],j['delta_upper'],j['source_upper_slack'],j['repair'],w.get('cell',''),w.get('J',''),w.get('reason',''),j['upper_certificate']['complete_cells'],j['bisections']])))
            for i,(a,b,t,p,u) in enumerate(domain.domains(pools[q['family'],q['L']],Q(q['epsilon']),j['T'],j['P'])):
                tables['momentum-admission-support.csv'].append(dict(zip(COLUMNS['momentum-admission-support.csv'],[
                    q['family'],q['L'],q['epsilon'],j['T'],j['P'],i,a,b,*t,*p,*u,j['delta_upper']])))
            if j['base_gate']=='VIOLATION':largest.append({'family':q['family'],'L':q['L'],'epsilon':q['epsilon'],'T':j['T'],'P':j['P'],
                'delta_lower_outward':outward(j['delta_lower']),'delta_upper_outward':outward(j['delta_upper'],True),'repair':j['repair']})
    for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ']:
        for cohort in ['LOW','HIGH','POOLED']:
            queries=[q for q in report['queries'] if q['shape']==shape and q['family'].endswith(':'+cohort)];good=[q for q in queries if q['status']=='COMPATIBLE']
            groups.append({'shape':shape,'cohort':cohort,'queries':len(queries),'incompatible':len(queries)-len(good),'compatible':len(good),
                **{k:sum(q['quantifiers'][k] for q in good) for k in ['exists_T_exists_P','forall_T_exists_P','forall_T_forall_P']}})
    for tn,pn in domain.PAIRS:
        jobs=[j for q in report['queries'] for j in q['jobs'] if (j['T'],j['P'])==(tn,pn)]
        pairgroups.append({'T':tn,'P':pn,'jobs':len(jobs),'base_gates':dict(Counter(j['base_gate'] for j in jobs)),'repairs':dict(Counter(j['repair'] for j in jobs))})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    largest=sorted(largest,key=lambda x:Q(x['delta_lower_outward']),reverse=True)[:8]
    result={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'corner_groups':pairgroups,'largest_discrepancies':largest,
        'quantifiers':{k:sum(q['quantifiers'][k] for q in report['queries'] if q['quantifiers']) for k in ['exists_T_exists_P','forall_T_exists_P','forall_T_forall_P']},
        'CSV':{n:{'sha256':__import__('hashlib').sha256(raw).hexdigest(),'data_rows':len(tables[n])} for n,raw in payloads.items()},
        'conditional_ideal_disk_only':True,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return result,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['momentum-admission-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':analysis['counts'],'quantifiers':analysis['quantifiers'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
