"""Full view,continuous cover and complete anchored-curve exports."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import gzip
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/service-optimum-v1';OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));import optimum_records as record
import optimum_audit as domain
FREEZE='5ad88ce7d40dfad1af39f9d86cf17e944714bb3a7ab4fcde1d0d12df915a6371'
COLUMNS={
 'service-optimum-views.csv':['family','shape','L','epsilon','sigma','parent_status','status','old_lower','old_upper','old_gap','new_lower','new_upper','new_gap','lower_source','relaxation_lower','relaxation_upper','local_dual_J','cover_offset','cover_count','new_J','new_CT','new_service','new_p_lower','new_p_upper','new_eta','new_power_min','power_dual_J'],
 'service-optimum-covers.csv.gz':['query_index','floor_index','family','L','epsilon','sigma','base_cell','J_lo','J_hi','branch','ratio_upper'],
 'service-optimum-support.csv':['family','L','epsilon','sigma','segment','J_lo','J_hi','T_slope','T_intercept','P_slope','P_intercept']}

def outward(v,upper=False,places=10):
    x=Q(v)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json');raw,covers=record.read_covers(STAGE/'results/covers.json.gz')
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json') and audit['summary']==report['counts'] and record.digest(raw)==report['cover_payload_sha256']
    pools={(f['id'],c['L']):c['envelopes'] for f,c,q,old in record.cohort()};tables={n:[] for n in COLUMNS};examples=[];groups=[]
    def add(name,values):
        key='service-optimum-'+name;tables[key].append(dict(zip(COLUMNS[key],values,strict=True)))
    for qi,row in enumerate(report['queries']):
        for si,v in enumerate(row['views']):
            obj=v['optimization'] or {};e=obj.get('enclosure') or {};old=v['parent_enclosure'] or {};r=obj.get('relaxation') or {};j=obj.get('new_anchor') or {};local=r.get('lower_dual') or {};dual=j.get('lower_dual') or {}
            add('views.csv',[*[row[k] for k in ['family','shape','L','epsilon']],v['sigma'],v['parent_status'],v['status'],
                *[old.get(k,'') for k in ['lower','upper','gap']],*[e.get(k,'') for k in ['lower','upper','gap']],obj.get('lower_source',''),
                r.get('lower',''),r.get('upper',''),local.get('J',''),r.get('cover_offset',''),r.get('cover_count',''),
                *[j.get(k,'') for k in ['J','CT','service','minimum_p_lower','minimum_p_upper','efficiency_witness','global_power_min']],dual.get('J','')])
            if not obj:continue
            for leaf in covers[r['cover_offset']:r['cover_offset']+r['cover_count']]:
                qidx,sidx,i,a,b,kind=leaf;assert [qidx,sidx]==[qi,si]
                add('covers.csv.gz',[qi,si,row['family'],row['L'],row['epsilon'],v['sigma'],i,a,b,kind,r['upper']])
            if j:
                parts=domain.old.bases(pools[row['family'],row['L']],Q(row['epsilon']))
                for i,(a,b,T,P,*_) in enumerate(domain.old.geometry(parts,row['shape'],Q(row['L']),Q(j['J']),Q(j['CT']),Q(j['minimum_p_upper']))):
                    add('support.csv',[row['family'],row['L'],row['epsilon'],v['sigma'],i,a,b,*T,*P])
            examples.append({'family':row['family'],'L':row['L'],'epsilon':row['epsilon'],'sigma':v['sigma'],'status':v['status'],
                'old_lower_outward':outward(old['lower']),'old_upper_outward':outward(old['upper'],True),'old_gap_outward':outward(old['gap'],True),
                'lower_outward':outward(e['lower']),'upper_outward':outward(e['upper'],True),'gap_outward':outward(e['gap'],True),'new_gap_exact':e['gap'],
                'actual_service':j.get('service'),'lower_source':obj['lower_source']})
    for sigma in dict.fromkeys(v['sigma'] for row in report['queries'] for v in row['views']):
        views=[v for row in report['queries'] for v in row['views'] if v['sigma']==sigma];good=[v for v in views if v['optimization']]
        groups.append({'sigma':sigma,'views':len(views),'statuses':dict(Counter(v['status'] for v in views)),
            'newly_within_gap':sum(Q(v['parent_enclosure']['gap'])>Q(1,10000) and v['status']=='WITHIN_DECLARED_GAP' for v in good)})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    result={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json','results/covers.json.gz']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'examples':examples,
        'largest_remaining_gaps':sorted(examples,key=lambda e:Q(e['new_gap_exact']),reverse=True)[:8],
        'CSV':{n:{'uncompressed_sha256':record.digest(raw),'data_rows':len(tables[n])} for n,raw in payloads.items()},
        'exact_global_optimum_claimed':False,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return result,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['service-optimum-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert (gzip.decompress(path.read_bytes()) if name.endswith('.gz') else path.read_bytes())==raw,name
        elif name.endswith('.gz'):record.write_covers(path,raw)
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':analysis['counts'],'groups':analysis['groups'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
