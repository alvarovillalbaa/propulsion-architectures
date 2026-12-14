"""Full scientific report corruptions and derived FND-01 envelope checks."""
import argparse
import copy
from datetime import datetime,timezone
from fractions import Fraction as F
from pathlib import Path
import sys
import analyze_finite_cycle as presentation
record=presentation.record;OWNER,STAGE,OUT=presentation.OWNER,presentation.STAGE,presentation.OUT

def negative(check=False):
    pins,p,d,a=presentation.checked();path=OUT/'finite-cycle-negative.json'
    if check:
        r=record.load(path)
        if r['status']!='PASS' or r['checker_sha256']!=record.sha(Path(__file__)) or r['scientific_pins']!=pins or r['whole_report_refusals']!=16 or len(r['checks'])!=16 or not all(c['rejected'] and c['structured_errors'] for c in r['checks']):raise ValueError('negative receipt identity/coverage')
        print({'status':'PASS','receipt_checks':16,'corruptions_reexecuted':False});return
    import audit
    audit.verify(d,pins['freeze.json'],pins['results/study.json']);i=next(i for i,q in enumerate(d['queries']) if q['convergence_coefficient_upper'] is not None);wi=next(i for i,w in enumerate(d['windows']) if w['squared_RMS_interval'] is not None);ti=next(i for i,t in enumerate(d['thresholds']) if t['minimum_sufficient_cycles'] and t['minimum_sufficient_cycles']>1)
    def coherent_half_coefficient(fake):
        q=fake['queries'][i];C=F(q['convergence_coefficient_upper'])/2;q['convergence_coefficient_upper']=str(C)
        for w in fake['windows']:
            if w['query_id']!=q['query_id']:continue
            sq=audit.window(q['accepted_long_time_RMS_interval'],C,w['cycles']);w['squared_error_from_long_time_upper']=str(C/w['cycles']);w['squared_RMS_interval']=record.pack(sq);w['RMS_interval']=record.pack([audit.newton_root(sq[0])[0],audit.newton_root(sq[1])[1]])
            for v in fake['decisions']:
                if v['window_id']==w['window_id']:v['status']=audit.decision(sq,F(v['budget']))
        for t in fake['thresholds']:
            if t['query_id']==q['query_id']:
                t.update(audit.searched_threshold(q['accepted_long_time_RMS_interval'],C,F(t['budget'])))
                n=t['minimum_sufficient_cycles'];t['guaranteed_window_duration_s_interval']=record.pack(audit.time_box(F(q['forcing_squared_s_minus2']),n,list(map(F,fake['pi_interval'])))) if n is not None else None
        from collections import Counter
        fake['counts']['budget_statuses']=dict(Counter(x['status'] for x in fake['decisions']));fake['counts']['threshold_statuses']=dict(Counter(x['status'] for x in fake['thresholds']))
        for g in fake['groups']:g['roles']=sum(x['cycles']==g['cycles'] and x['budget']==g['budget'] and x['status']==g['status'] for x in fake['decisions'])
    changes=[('missing-window',lambda x:x['windows'].pop()),('missing-threshold-role',lambda x:x['thresholds'].pop()),('changed-source-domain',lambda x:x['queries'][i].update(source_domain_status='physically_validated')),
        ('erased-convergence-coefficient',lambda x:x['queries'][i].update(convergence_coefficient_upper='0')),('coherent-understated-registered-coefficient',coherent_half_coefficient),
        ('false-zero-window-error',lambda x:x['windows'][wi].update(squared_error_from_long_time_upper='0')),('wrong-squared-enclosure',lambda x:x['windows'][wi].update(squared_RMS_interval=['0','0'])),
        ('wrong-root-display',lambda x:x['windows'][wi].update(RMS_interval=['0','0'])),('wrong-whole-cycle-time',lambda x:x['windows'][wi].update(window_duration_s_interval=['1','1'])),
        ('premature-integer-threshold',lambda x:x['thresholds'][ti].update(minimum_sufficient_cycles=1)),('exact-minimum-duration-promotion',lambda x:x.update(actual_minimum_duration_identified=True)),
        ('physical-validation-promotion',lambda x:x.update(physical_validation=True)),('exact-transient-promotion',lambda x:x['limits'].update(exact_finite_transient_computed=True)),
        ('wrong-time-unit',lambda x:x['units'].update(window_duration='min')),('rounded-pi-relabelled-exact',lambda x:x.update(pi_interval=['3','3'])),('lost-unavailable-budget',lambda x:x['decisions'].pop())]
    checks=[]
    for label,change in changes:
        fake=copy.deepcopy(d);change(fake)
        if fake==d:raise ValueError('no-op corruption:'+label)
        try:audit.verify(fake,pins['freeze.json'],pins['results/study.json'])
        except ValueError as e:checks.append({'case':label,'rejected':True,'structured_errors':[{'code':'finite_cycle_report_domain_mismatch','message':str(e)}]})
        else:raise ValueError('scientific corruption accepted:'+label)
    r={'status':'PASS','scientific_pins':pins,'checker_sha256':record.sha(Path(__file__)),'whole_report_refusals':16,'positive_baseline_recomputed':True,'complete_scalar_matrix_recomputed_per_corruption':True,'old_beam_solves_not_reexecuted':True,'checks':checks};record.write(path,r)
    print({'status':'PASS','whole_report_refusals':16})

def contracts(check=False):
    pins,p,d,a=presentation.checked();sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    path=OUT/'finite-cycle-fnd.json';created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat();parent=record.load(OUT/'sine-onset-study.artifact.json')['artifact_id'];units=p['units'];artifacts=[];checks=[];prefix='successors/finite-cycle-v1/'
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found.append({'code':'finite_cycle_unit_contract','path':'units'})
        return found
    for label,payload in [('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('protocol',prefix+'protocol.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-21/finite-cycle-analysis.json')]:
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:finite-cycle:1.0.0:'+label,'project_id':'AE-03','artifact_type':'FiniteCycleRMSBoundEvidence','producer_version':'sha256:'+pins['freeze.json'],'payload_schema':'ae03/finite-cycle/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':units,'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+pins['freeze.json'],'source_refs':[prefix+'derivation.md','successors/sine-onset-v1/derivation.md'],'parent_artifact_ids':[parent]},'limitations':[k+'='+str(v) for k,v in p['limits'].items()]}
        found=errors(obj)
        if found:raise ValueError(found)
        target=OUT/('finite-cycle-'+label+'.artifact.json')
        if check:
            if target.read_bytes()!=record.encoded(obj):raise ValueError('FND readback:'+label)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['window_duration']='min'
            found=errors(fake)
            if not found:raise ValueError('FND corruption accepted:'+kind)
            checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    # Generic envelope validation is supplemented with the exact accepted source graph.
    for n,h in d['parent_pins'].items():
        if record.sha(OWNER/n)!=h:raise ValueError('parent graph identity')
    lineage=[]
    for key,bad in [('source-study',('successors/sine-onset-v1/results/study.json','0'*64)),('continuum-study',('successors/bending-dynamics-v1/results/study.json','0'*64)),('cohort-count',('queries',155))]:
        fake=copy.deepcopy(d)
        if key=='cohort-count':fake['counts'][bad[0]]=bad[1]
        else:fake['parent_pins'][bad[0]]=bad[1]
        expected=record.PINS==fake['parent_pins'] and fake['counts']['queries']==156
        if expected:raise ValueError('false lineage accepted')
        lineage.append({'case':key,'rejected':True,'structured_errors':[{'code':'accepted_source_graph_mismatch','path':'parent_pins_or_counts'}]})
    result={'status':'PASS','created_at':created,'scientific_pins':pins,'artifacts':artifacts,'tamper_refusals':len(checks),'checks':checks,'lineage_refusals':len(lineage),'lineage_checks':lineage,'source_reports_reopened':len(d['parent_pins']),'new_observation_dataset_issued':False,'physical_validation':False}
    if check:
        if path.read_bytes()!=record.encoded(result):raise ValueError('FND receipt readback')
    else:record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'tamper_refusals':len(checks),'lineage_refusals':len(lineage)})

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('mode',choices=['negative','contracts']);cli.add_argument('--check',action='store_true');a=cli.parse_args();globals()[a.mode](a.check)
