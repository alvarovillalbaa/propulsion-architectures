"""Full query denominator,vanishing-load witnesses and complete affine supports."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/unit-ceiling-v1.0.1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import unit_records as record
import unit_audit as domain
FREEZE='fc24631308a7afe8c1e39caea126b7085ca6d9cfc8bae7d619f1e115ba2c7ed8'
PREFIX='unit-ceiling-correction'
COLUMNS={
 PREFIX+'-queries.csv':['family','shape','cohort','L','epsilon','parent_status','status','parent_lower','parent_upper','J','K','t_max','exact_supremum','supremum_attained'],
 PREFIX+'-witnesses.csv':['family','L','epsilon','exponent','J','t','p','anchor_eta','one_minus_eta','global_power_min','complete_cells'],
 PREFIX+'-support.csv':['family','L','epsilon','role','exponent','segment','J_lo','J_hi','T_slope','T_intercept','P_slope','P_intercept']}

def outward(v,upper=False,places=12):
    x=Q(v)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json') and audit['summary']==report['counts']
    pools={(f['id'],c['L']):c['envelopes'] for f,c,q,old in record.cohort()};tables={n:[] for n in COLUMNS};groups=[];examples=[]
    def add(name,values):
        key=PREFIX+'-'+name;tables[key].append(dict(zip(COLUMNS[key],values,strict=True)))
    for row in report['queries']:
        cert=row['certificate'] or {};prior=row['parent_enclosure'] or {}
        add('queries.csv',[row['family'],row['shape'],row['family'].split(':')[-1],row['L'],row['epsilon'],row['parent_status'],row['status'],
            prior.get('lower',''),prior.get('upper',''),*[cert.get(k,'') for k in ['J','K','t_max','exact_supremum','supremum_attained']]])
        if row['status']!='UNIT_SUPREMUM_NOT_ATTAINED':continue
        parts=domain.old.bases(pools[row['family'],row['L']],Q(row['epsilon']));x,K,tmax=map(Q,[cert[k] for k in ['J','K','t_max']]);L=Q(row['L'])
        curves=[('ZERO_LIMIT','',Q(0),Q(0)),('TOP','',tmax,x*tmax+K*tmax*tmax)]
        for sample in cert['sample_witnesses']:
            add('witnesses.csv',[row['family'],row['L'],row['epsilon'],sample['exponent'],str(x),*[sample[k] for k in ['t','p','anchor_eta','one_minus_eta','global_power_min','complete_cells']]])
            curves.append(('POSITIVE_SAMPLE',sample['exponent'],Q(sample['t']),Q(sample['p'])))
        for role,n,t,power in curves:
            for i,(a,b,T,P,*_) in enumerate(domain.old.geometry(parts,'LIPSCHITZ',L,x,t,power)):
                add('support.csv',[row['family'],row['L'],row['epsilon'],role,n,i,a,b,*T,*P])
        first,last=cert['sample_witnesses'][0],cert['sample_witnesses'][-1]
        examples.append({'family':row['family'],'L':row['L'],'epsilon':row['epsilon'],'J':str(x),'t_max':str(tmax),
            'first_eta_lower_outward':outward(first['anchor_eta']),'last_eta_lower_outward':outward(last['anchor_eta']),
            'last_gap_upper_outward':outward(last['one_minus_eta'],True),'last_t':last['t'],'last_p':last['p'],
            'exact_supremum':'1','supremum_attained':False})
    for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ']:
        for cohort in ['LOW','HIGH','POOLED']:
            rows=[r for r in report['queries'] if r['shape']==shape and r['family'].endswith(':'+cohort)];counts=Counter(r['status'] for r in rows)
            groups.append({'shape':shape,'cohort':cohort,'queries':len(rows),'incompatible':counts['SOURCE_INCOMPATIBLE'],
                'strict_subunit_retained':counts['RETAINED_STRICT_SUBUNIT_ENCLOSURE'],'unit_supremum_not_attained':counts['UNIT_SUPREMUM_NOT_ATTAINED'],
                'unit_ceiling_unresolved':counts['UNIT_CEILING_UNRESOLVED']})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    analysis={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'certified_examples':examples,
        'CSV':{n:{'sha256':__import__('hashlib').sha256(raw).hexdigest(),'data_rows':len(tables[n])} for n,raw in payloads.items()},
        'continuous_family_proof_not_finite_sample_inference':True,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return analysis,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads[PREFIX+'-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':analysis['counts'],'groups':analysis['groups'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
