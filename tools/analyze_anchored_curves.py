"""Complete anchor proposals,power brackets,full curves and strict dual tables."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/anchored-curves-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import anchor_records as record
import anchor_audit as domain
FREEZE='6e5ab8e507817c24ec1d35e315a8a684bb4f16220a4c791b06769de95b98d27e'
COLUMNS={
 'anchored-curves-queries.csv':['family','shape','cohort','L','epsilon','parent_status','status','old_lower','new_lower','upper','old_gap','new_gap','gap_status','best_job','strict_improvement','newly_resolved'],
 'anchored-curves-jobs.csv':['family','L','epsilon','job','kind','J','t','proposed_p','proposal_eta','proposal_status','minimum_p_lower','minimum_p_upper','eta_witness','cells','lower_dual_J','lower_dual_reason','proposal_dual_J','proposal_dual_reason'],
 'anchored-curves-support.csv':['family','L','epsilon','job','kind','segment','J_lo','J_hi','T_slope','T_intercept','P_slope','P_intercept'],
 'anchored-curves-duals.csv':['family','L','epsilon','job','kind','dual_role','J','cell','reason']}

def outward(v,upper=False,places=10):
    x=Q(v)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json') and audit['summary']==report['counts']
    prior=record.load(record.PARENT/'results/study.json');parents={(q['family'],q['L'],q['epsilon']):q for q in prior['queries']}
    source=record.load(record.PEAK/'results/study.json');pools={(f['id'],c['L']):c['envelopes'] for f in source['families'] for c in f['caps']}
    tables={n:[] for n in COLUMNS};examples=[];groups=[]
    for q in report['queries']:
        e=q['enclosure'] or {};old=parents[q['family'],q['L'],q['epsilon']]['coupled'] or {};improved=bool(e) and Q(e['lower'])>Q(old['supremum_lower'])
        newly=bool(e) and e['status']=='ENCLOSED_WITHIN_DECLARED_GAP' and old['status']=='ENCLOSED_UNRESOLVED_GAP'
        tables['anchored-curves-queries.csv'].append(dict(zip(COLUMNS['anchored-curves-queries.csv'],[
            q['family'],q['shape'],q['family'].split(':')[-1],q['L'],q['epsilon'],q['parent_status'],q['status'],old.get('supremum_lower',''),e.get('lower',''),e.get('upper',''),old.get('gap_upper',''),e.get('gap',''),e.get('status',''),e.get('best_job',''),improved,newly])))
        if not e:continue
        parts=domain.bases(pools[q['family'],q['L']],Q(q['epsilon']))
        for i,j in enumerate(q['jobs']):
            low=j['minimum_p_lower_dual'] or {};proposal=j['proposal_dual'] or {}
            tables['anchored-curves-jobs.csv'].append(dict(zip(COLUMNS['anchored-curves-jobs.csv'],[
                q['family'],q['L'],q['epsilon'],i,j['kind'],j['J'],j['t'],j['p'],j['proposal_eta'],j['proposal_status'],j['minimum_p_lower'],j['minimum_p_upper'],j['eta_witness'],j['complete_cells'],low.get('J',''),low.get('reason',''),proposal.get('J',''),proposal.get('reason','')])))
            curve=domain.geometry(parts,q['shape'],Q(q['L']),Q(j['J']),Q(j['t']),Q(j['minimum_p_upper']))
            for k,(l,h,T,P,*_) in enumerate(curve):tables['anchored-curves-support.csv'].append(dict(zip(COLUMNS['anchored-curves-support.csv'],[q['family'],q['L'],q['epsilon'],i,j['kind'],k,l,h,*T,*P])))
            for role,w in [('proposal',proposal),('minimum_lower',low)]:
                if w:tables['anchored-curves-duals.csv'].append(dict(zip(COLUMNS['anchored-curves-duals.csv'],[
                    q['family'],q['L'],q['epsilon'],i,j['kind'],role,w['J'],'' if w['cell'] is None else w['cell'],w['reason']])))
        examples.append({'family':q['family'],'L':q['L'],'epsilon':q['epsilon'],'status':e['status'],'newly_resolved':newly,
            'old_lower_outward':outward(old['supremum_lower']),'lower_outward':outward(e['lower']),'upper_outward':outward(e['upper'],True),'gap_outward':outward(e['gap'],True),
            'improvement_outward':outward(Q(e['lower'])-Q(old['supremum_lower'])),'local_proposal_status':q['jobs'][0]['proposal_status'],'best_kind':q['jobs'][e['best_job']]['kind']})
    for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ']:
        for cohort in ['LOW','HIGH','POOLED']:
            rows=[q for q in report['queries'] if q['shape']==shape and q['family'].endswith(':'+cohort)];good=[q for q in rows if q['enclosure']]
            groups.append({'shape':shape,'cohort':cohort,'queries':len(rows),'incompatible':len(rows)-len(good),'compatible':len(good),
                'within_declared_gap':sum(q['enclosure']['status']=='ENCLOSED_WITHIN_DECLARED_GAP' for q in good),
                'unresolved_gap':sum(q['enclosure']['status']=='ENCLOSED_UNRESOLVED_GAP' for q in good),
                'local_proposals_extendable':sum(q['jobs'][0]['proposal_status']=='EXTENDABLE' for q in good),
                'strict_improvements':sum(Q(q['enclosure']['lower'])>Q(parents[q['family'],q['L'],q['epsilon']]['coupled']['supremum_lower']) for q in good)})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    result={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,
        'largest_improvements':sorted(examples,key=lambda x:Q(x['improvement_outward']),reverse=True)[:6],
        'largest_remaining_gaps':sorted(examples,key=lambda x:Q(x['gap_outward']),reverse=True)[:6],
        'newly_resolved_examples':[v for v in examples if v['newly_resolved']][:6],
        'local_nonextension_examples':[v for v in examples if v['local_proposal_status']=='NO_EXTENSION'][:6],
        'CSV':{n:{'sha256':__import__('hashlib').sha256(raw).hexdigest(),'data_rows':len(tables[n])} for n,raw in payloads.items()},
        'global_anchor_optimization_claimed':False,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return result,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['anchored-curves-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':analysis['counts'],'groups':analysis['groups'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
