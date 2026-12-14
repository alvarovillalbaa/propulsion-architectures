"""Full adaptive/width/ratio tables preserving the parent unresolved outcome."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/graded-rotating-v1';OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE))
import record
FREEZE='fb7512e9001ef6f166ac7468e59dc6d70c17cb11710b4c90008c909589516113'


def csv_bytes(rows):
    buffer=io.StringIO(newline='');w=csv.DictWriter(buffer,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return buffer.getvalue().encode()
def width(pair):
    a,b=map(Q,pair);return (b-a)/max(abs((a+b)/2),Q('1e-12'))
def mm_pair(pair):
    out=[]
    for j,t in enumerate(pair):
        x=Q(t)*10**9;n=x.numerator//x.denominator if not j else -((-x.numerator)//x.denominator)
        sign='-' if n<0 else '';n=abs(n);out.append(sign+str(n//10**6)+'.'+str(n%10**6).zfill(6))
    return out
def score_row(r):
    a=r.get('minimum_interval_m',['','']);b=r.get('maximum_interval_m',['',''])
    c=r.get('candidate_minimum_interval_m',['','']);d=r.get('candidate_maximum_interval_m',['',''])
    return {'case':r['case'],'cap_ratio':r['cap_ratio'],'rpm':r['rpm'],'mesh':r['mesh'],'operator_id':r.get('operator_id',''),
        'source_status':r['source_status'],'inherited_domain_status':r['inherited_domain_status'],'status':r['status'],
        'candidate_minimum_lower_m':c[0],'candidate_minimum_upper_m':c[1],'candidate_maximum_lower_m':d[0],'candidate_maximum_upper_m':d[1],
        'minimum_lower_m':a[0],'minimum_upper_m':a[1],'maximum_lower_m':b[0],'maximum_upper_m':b[1],
        'minimum_width_status':r.get('minimum_width_status',''),'maximum_width_status':r.get('maximum_width_status','')}


def analyze():
    p=record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    if audit['status']!='PASS' or audit['study_sha256']!=record.sha(STAGE/'results/study.json'):raise ValueError('unaccepted audit')
    parent=record.load(OWNER/p['parent_study']);old={(r['case'],r['cap_ratio'],r['rpm']):r for r in parent['rows'] if r['mesh'] in (0,64)}
    transitions=[];ratios=[]
    for r in report['final']:
        before=old[(r['case'],r['cap_ratio'],r['rpm'])]
        if r['source_status']!=before['source_status'] or r['inherited_domain_status']!=before['inherited_domain_status']:raise ValueError('parent class/domain changed')
        ratio={'case':r['case'],'cap_ratio':r['cap_ratio'],'rpm':r['rpm'],'source_status':r['source_status'],
            'inherited_domain_status':r['inherited_domain_status'],'ratio_lower_exact':'','ratio_upper_exact':'','status':'INFEASIBLE_CLASS'}
        if r['status']=='CERTIFIED_ENDPOINTS':
            for name in ['minimum','maximum']:
                oldwidth=width(before[name+'_interval_m']);newwidth=width(r[name+'_interval_m'])
                a,b=map(Q,before[name+'_interval_m']);c,d=map(Q,r[name+'_interval_m'])
                if not a<=c<=d<=b or newwidth>oldwidth:raise ValueError('refinement widened a parent interval')
                oldstatus=before[name+'_width_status'];newstatus=r[name+'_width_status']
                outcome='RESOLVED_PARENT_WIDTH' if oldstatus=='UNRESOLVED_NUMERICAL_WIDTH' and newstatus=='WITHIN_NUMERICAL_WIDTH_TARGET' else 'ALREADY_WITHIN_TARGET' if oldstatus=='WITHIN_NUMERICAL_WIDTH_TARGET' else 'STILL_UNRESOLVED'
                transitions.append({'case':r['case'],'cap_ratio':r['cap_ratio'],'rpm':r['rpm'],'endpoint':name,
                    'inherited_domain_status':r['inherited_domain_status'],'parent_width_status':oldstatus,'new_width_status':newstatus,
                    'parent_relative_width_exact':str(oldwidth),'new_relative_width_exact':str(newwidth),
                    'width_reduction_factor_exact':str(oldwidth/newwidth) if newwidth else '',
                    'selected_mesh':r['mesh'],'outcome':outcome})
            low,high=list(map(Q,r['minimum_interval_m'])),list(map(Q,r['maximum_interval_m']))
            if low[0]<=0:raise ValueError('positive endpoint needed for shape ratio')
            if r['source_status'] in ('ATTAINED_UNIQUE_LOAD','UNIQUE_ZERO_LOAD'):ratio.update(ratio_lower_exact='1',ratio_upper_exact='1',status='EXACT_ONE_IDENTICAL_LOAD')
            else:ratio.update(ratio_lower_exact=str(high[0]/low[1]),ratio_upper_exact=str(high[1]/low[0]),status='CERTIFIED_OPERATOR_SHAPE_RATIO')
        ratios.append(ratio)
    contrasts=[]
    for r in ratios:
        if r['rpm']!=0:continue
        for a,b in [(0,1500),(1500,3000),(0,3000)]:
            x=next(x for x in ratios if x['case']==r['case'] and x['cap_ratio']==r['cap_ratio'] and x['rpm']==a)
            y=next(x for x in ratios if x['case']==r['case'] and x['cap_ratio']==r['cap_ratio'] and x['rpm']==b)
            z={'case':r['case'],'cap_ratio':r['cap_ratio'],'slow_rpm':a,'fast_rpm':b,'source_status':r['source_status'],
                'inherited_domain_status':r['inherited_domain_status'],'gap_lower_exact':'','gap_upper_exact':'','status':'INFEASIBLE_CLASS'}
            if x['status']!='INFEASIBLE_CLASS':
                lo=Q(y['ratio_lower_exact'])-Q(x['ratio_upper_exact']);hi=Q(y['ratio_upper_exact'])-Q(x['ratio_lower_exact'])
                status='EXACT_EQUALITY' if lo==hi==0 else 'INCREASE_CERTIFIED' if lo>0 else 'DECREASE_CERTIFIED' if hi<0 else 'UNRESOLVED_RATIO_ORDER'
                z.update(gap_lower_exact=str(lo),gap_upper_exact=str(hi),status=status)
            contrasts.append(z)
    parent_rows=list(csv.DictReader((OUT/'rotating-extrema-ratio-contrasts.csv').open()))
    for r in parent_rows:
        new=next(x for x in contrasts if x['case']==r['case'] and x['cap_ratio']==r['cap_ratio'] and str(x['slow_rpm'])==r['slow_rpm'] and str(x['fast_rpm'])==r['fast_rpm'])
        if r['status']!='UNRESOLVED_RATIO_ORDER' and new['status']!=r['status']:raise ValueError('refinement contradicted a parent ratio certificate')
    chains=[{'chain_id':c['chain_id'],'card_id':c['card_id'],'rpm':c['rpm'],'member_cases':'|'.join(c['members']),
        'retained_levels':'|'.join(str(x['mesh']) for x in c['steps']),'selected_mesh':c['selected_mesh'],
        'stop_reason':c['stop_reason'],'operator_ids':'|'.join(str(x['operator_id']) for x in c['steps'])} for c in report['chains']]
    tables={'graded-rotating-trials.csv':[score_row(r) for r in report['trials']],
        'graded-rotating-final.csv':[score_row(r) for r in report['final']],
        'graded-rotating-width-transitions.csv':transitions,'graded-rotating-chains.csv':chains,
        'graded-rotating-ratios.csv':ratios,'graded-rotating-ratio-contrasts.csv':contrasts,
        'graded-rotating-parent-checks.csv':report['parent_continuum_checks']}
    payloads={n:csv_bytes(v) for n,v in tables.items()}
    worked=[]
    for r in report['final']:
        if r['case']=='uniform' and r['cap_ratio']=='unbounded':worked.append({'rpm':r['rpm'],'mesh':r['mesh'],
            'minimum_mm_outward':mm_pair(r['minimum_interval_m']),'maximum_mm_outward':mm_pair(r['maximum_interval_m'])})
    result={'status':'PASS','freeze_sha256':FREEZE,'study_sha256':record.sha(STAGE/'results/study.json'),
        'audit_sha256':record.sha(STAGE/'results/audit.json'),'counts':report['counts'],
        'width_transition_counts':dict(Counter(r['outcome'] for r in transitions)),
        'shape_ratio_order_counts':dict(Counter(r['status'] for r in contrasts)),
        'worked_uniform_uncapped':worked,'CSV_rows':{n:len(v) for n,v in tables.items()},
        'maximum_final_relative_width_exact':str(max(width(r[k]) for r in report['final'] if r['status']=='CERTIFIED_ENDPOINTS' for k in ['minimum_interval_m','maximum_interval_m'])),
        'all_parent_ratio_certificates_preserved':True,'new_measurements':0,'physical_validation':False}
    return result,tables,payloads


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    result,tables,payloads=analyze();outputs={OUT/'graded-rotating-analysis.json':record.encoded(result),**{OUT/n:v for n,v in payloads.items()}}
    for path,raw in outputs.items():
        if args.check:assert path.read_bytes()==raw,path
        else:
            with path.open('xb') as stream:stream.write(raw)
    rows=cells=0
    for name,wanted in tables.items():
        actual=list(csv.DictReader(io.StringIO((OUT/name).read_text(),newline='')));assert len(actual)==len(wanted)
        for a,b in zip(actual,wanted,strict=True):assert a=={k:str(v) for k,v in b.items()};cells+=len(a)
        rows+=len(actual)
    print({'status':'PASS','CSV_rows':rows,'CSV_cells':cells,'width_transitions':result['width_transition_counts'],'ratio_order_counts':result['shape_ratio_order_counts']})


if __name__=='__main__':main()
