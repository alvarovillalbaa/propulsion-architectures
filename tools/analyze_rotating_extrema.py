"""Complete endpoint/ratio tables with unresolved widths and refusals retained."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1]
STAGE=OWNER/'successors/rotating-extrema-v1';OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE))
import record
FREEZE='04b21395f9252bc3b2c2b9984889854ed54114059db07f0ba60ede53308d153a'


def csv_bytes(rows):
    s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return s.getvalue().encode()


def mm_pair(pair):
    values=[]
    for index,text in enumerate(pair):
        x=Q(text)*10**9
        n=x.numerator//x.denominator if not index else -((-x.numerator)//x.denominator)
        sign='-' if n<0 else '';n=abs(n)
        values.append(sign+str(n//10**6)+'.'+str(n%10**6).zfill(6))
    return values


def analyze():
    record.checked(FREEZE);r=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json')
    if a['status']!='PASS' or a['study_sha256']!=record.sha(STAGE/'results/study.json'):raise ValueError('unaccepted audit')
    scores=[]
    for x in r['rows']:
        low=x.get('minimum_interval_m',['','']);high=x.get('maximum_interval_m',['',''])
        scores.append({'case':x['case'],'cap_ratio':x['cap_ratio'],'rpm':x['rpm'],'mesh':x['mesh'],
            'operator_id':x.get('operator_id',''),'source_status':x['source_status'],'inherited_domain_status':x['inherited_domain_status'],
            'status':x['status'],'minimum_lower_m_exact':low[0],'minimum_upper_m_exact':low[1],
            'maximum_lower_m_exact':high[0],'maximum_upper_m_exact':high[1],
            'minimum_width_status':x.get('minimum_width_status',''),'maximum_width_status':x.get('maximum_width_status','')})
    final=[x for x in r['rows'] if x['mesh'] in (0,64)];ratios=[]
    for x in final:
        row={'case':x['case'],'cap_ratio':x['cap_ratio'],'rpm':x['rpm'],'source_status':x['source_status'],
            'inherited_domain_status':x['inherited_domain_status'],'ratio_lower_exact':'','ratio_upper_exact':'','status':'INFEASIBLE_CLASS'}
        if x['status']=='CERTIFIED_ENDPOINTS':
            lo,hi=list(map(Q,x['minimum_interval_m'])),list(map(Q,x['maximum_interval_m']))
            if lo[0]<=0:raise ValueError('source shape ratio needs positive displacement')
            if x['source_status'] in ('ATTAINED_UNIQUE_LOAD','UNIQUE_ZERO_LOAD'):
                row.update(ratio_lower_exact='1',ratio_upper_exact='1',status='EXACT_ONE_IDENTICAL_LOAD')
            else:row.update(ratio_lower_exact=str(hi[0]/lo[1]),ratio_upper_exact=str(hi[1]/lo[0]),status='CERTIFIED_OPERATOR_SHAPE_RATIO')
        ratios.append(row)
    contrasts=[]
    for x in ratios:
        if x['rpm']!=0:continue
        for low,high in [(0,1500),(1500,3000),(0,3000)]:
            slow=next(t for t in ratios if t['case']==x['case'] and t['cap_ratio']==x['cap_ratio'] and t['rpm']==low)
            fast=next(t for t in ratios if t['case']==x['case'] and t['cap_ratio']==x['cap_ratio'] and t['rpm']==high)
            row={'case':x['case'],'cap_ratio':x['cap_ratio'],'slow_rpm':low,'fast_rpm':high,'source_status':x['source_status'],
                'inherited_domain_status':x['inherited_domain_status'],'gap_lower_exact':'','gap_upper_exact':'','status':'INFEASIBLE_CLASS'}
            if slow['status']!='INFEASIBLE_CLASS':
                a,b=Q(fast['ratio_lower_exact'])-Q(slow['ratio_upper_exact']),Q(fast['ratio_upper_exact'])-Q(slow['ratio_lower_exact'])
                status='EXACT_EQUALITY' if a==b==0 else 'INCREASE_CERTIFIED' if a>0 else 'DECREASE_CERTIFIED' if b<0 else 'UNRESOLVED_RATIO_ORDER'
                row.update(gap_lower_exact=str(a),gap_upper_exact=str(b),status=status)
            contrasts.append(row)
    tables={'rotating-extrema-all.csv':scores,'rotating-extrema-final.csv':[x for x in scores if x['mesh'] in (0,64)],
        'rotating-extrema-ratios.csv':ratios,'rotating-extrema-ratio-contrasts.csv':contrasts,
        'rotating-extrema-parent-checks.csv':r['parent_continuum_checks']}
    payloads={n:csv_bytes(v) for n,v in tables.items()}
    worked=[]
    for x in final:
        if x['case']=='uniform' and x['cap_ratio']=='unbounded':
            ratio=next(v for v in ratios if v['case']==x['case'] and v['cap_ratio']==x['cap_ratio'] and v['rpm']==x['rpm'])
            worked.append({'rpm':x['rpm'],'minimum_mm_outward':mm_pair(x['minimum_interval_m']),
                'maximum_mm_outward':mm_pair(x['maximum_interval_m']),
                'shape_ratio_interval':[ratio['ratio_lower_exact'],ratio['ratio_upper_exact']]})
    result={'status':'PASS','freeze_sha256':FREEZE,'study_sha256':record.sha(STAGE/'results/study.json'),
        'audit_sha256':record.sha(STAGE/'results/audit.json'),'counts':r['counts'],
        'shape_ratio_order_counts':dict(Counter(x['status'] for x in contrasts)),
        'worked_uniform_uncapped':worked,'CSV_rows':{n:len(v) for n,v in tables.items()},
        'unresolved_widths_preserved':151,'new_measurements':0,'physical_validation':False,
        'ratio_meaning':'Conditional sharp max/min response at fixed source force/root moment;not noise,material superiority or rotor feasibility.'}
    if r['counts']['final_width_statuses'].get('UNRESOLVED_NUMERICAL_WIDTH',0)!=result['unresolved_widths_preserved']:raise ValueError('first width count differs')
    return result,tables,payloads


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    r,tables,payloads=analyze();outputs={OUT/'rotating-extrema-analysis.json':record.encoded(r),**{OUT/n:v for n,v in payloads.items()}}
    for path,raw in outputs.items():
        if args.check:assert path.read_bytes()==raw,path
        else:
            with path.open('xb') as stream:stream.write(raw)
    rows=cells=0
    for name,wanted in tables.items():
        actual=list(csv.DictReader(io.StringIO((OUT/name).read_text(),newline='')));assert len(actual)==len(wanted)
        for a,b in zip(actual,wanted,strict=True):assert a=={k:str(v) for k,v in b.items()};cells+=len(a)
        rows+=len(actual)
    print({'status':'PASS','CSV_rows':rows,'CSV_cells':cells,'unresolved_widths_preserved':151,'ratio_order_counts':r['shape_ratio_order_counts']})


if __name__=='__main__':main()
