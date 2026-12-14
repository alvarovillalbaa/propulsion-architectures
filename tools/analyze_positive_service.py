"""Complete capacity,service-floor and whole-curve certificate exports."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/positive-service-v1';OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));import service_records as record
import service_audit as domain
FREEZE='ebcd178ef588bf0ca75b64e88e667949c158c4d7797cad0689497e10600160d7'
COLUMNS={
 'positive-service-queries.csv':['family','shape','L','epsilon','parent_status','source_lower','source_upper','maximum_service','maximizing_J','capacity_CT','capacity_CP','capacity_cells'],
 'positive-service-views.csv':['family','shape','L','epsilon','sigma','status','J','CT','service','power_lower','power_upper','efficiency_lower','efficiency_upper','gap','universal_cap_upper','global_power_min','cells','lower_dual_J'],
 'positive-service-support.csv':['family','L','epsilon','role','sigma','segment','J_lo','J_hi','T_slope','T_intercept','P_slope','P_intercept'],
 'positive-service-capacity-duals.csv':['family','L','epsilon','segment','J_lo','J_hi','Thi_slope','Thi_intercept','capacity']}

def outward(v,upper=False,places=10):
    x=Q(v)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json') and audit['summary']==report['counts']
    pools={(f['id'],c['L']):c['envelopes'] for f,c,q,old in record.cohort()};tables={n:[] for n in COLUMNS};examples=[];groups=[]
    def add(name,values):
        key='positive-service-'+name;tables[key].append(dict(zip(COLUMNS[key],values,strict=True)))
    for row in report['queries']:
        cap=row['capacity'] or {};source=row['source_enclosure'] or {};parts=None;curves=[]
        add('queries.csv',[*[row[k] for k in ['family','shape','L','epsilon','parent_status']],source.get('lower',''),source.get('upper',''),
            *[cap.get(k,'') for k in ['maximum_service','J','CT','CP','complete_cells']]])
        if cap:
            parts=domain.old.bases(pools[row['family'],row['L']],Q(row['epsilon']));curves.append(('CAPACITY','',cap['J'],cap['CT'],cap['CP']))
            for i,(a,b,tl,th,pl,ph) in enumerate(parts):add('capacity-duals.csv',[row['family'],row['L'],row['epsilon'],i,a,b,*th,cap['maximum_service']])
        for view in row['views']:
            j=view['witness'] or {};e=view['enclosure'] or {};u=view['universal_cap'] or {};dual=j.get('lower_dual') or {}
            add('views.csv',[*[row[k] for k in ['family','shape','L','epsilon']],view['sigma'],view['status'],
                *[j.get(k,'') for k in ['J','CT','service','minimum_p_lower','minimum_p_upper']],e.get('lower',''),e.get('upper',''),e.get('gap',''),u.get('upper',''),
                j.get('global_power_min',''),j.get('complete_cells',''),dual.get('J','')])
            if j:
                curves.append(('SERVICE',view['sigma'],j['J'],j['CT'],j['minimum_p_upper']))
                if row['parent_status']=='UNIT_SUPREMUM_NOT_ATTAINED':examples.append({'family':row['family'],'L':row['L'],'epsilon':row['epsilon'],'sigma':view['sigma'],
                    'maximum_service':cap['maximum_service'],'actual_service':j['service'],'lower_outward':outward(e['lower']),'upper_outward':outward(e['upper'],True),'gap_outward':outward(e['gap'],True)})
        for role,sigma,x,t,power in curves:
            for i,(a,b,T,P,*_) in enumerate(domain.old.geometry(parts,row['shape'],Q(row['L']),Q(x),Q(t),Q(power))):
                add('support.csv',[row['family'],row['L'],row['epsilon'],role,sigma,i,a,b,*T,*P])
    for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ']:
        for cohort in ['LOW','HIGH','POOLED']:
            rows=[r for r in report['queries'] if r['shape']==shape and r['family'].endswith(':'+cohort)]
            groups.append({'shape':shape,'cohort':cohort,'queries':len(rows),'compatible_capacity_certificates':sum(r['capacity'] is not None for r in rows),
                'view_statuses':dict(Counter(v['status'] for r in rows for v in r['views']))})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    analysis={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'former_unit_examples':examples,
        'CSV':{n:{'sha256':__import__('hashlib').sha256(raw).hexdigest(),'data_rows':len(tables[n])} for n,raw in payloads.items()},
        'physical_service_requirement_qualified':False,'global_efficiency_optimum_claimed':False,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return analysis,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['positive-service-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':analysis['counts'],'groups':analysis['groups'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
