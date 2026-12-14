"""Scientific whole-report corruption tests and derived-only FND01 exchange."""
import argparse
import copy
from datetime import datetime,timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/shifted-window-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_shifted_window import FREEZE,STUDY,AUDIT
def negative(check=False):
    d=record.load(STAGE/'results/study.json');assert audit.verify(d,FREEZE,STUDY)==record.load(STAGE/'results/audit.json') and record.sha(STAGE/'results/audit.json')==AUDIT
    q=next(i for i,r in enumerate(d['queries']) if r['H_upper'] is not None);outside=next(i for i,r in enumerate(d['queries']) if r['H_upper'] is not None and r['source_domain_status']=='outside_declared_1D_domain');unavailable=next(i for i,r in enumerate(d['queries']) if r['H_upper'] is None)
    w=next(i for i,r in enumerate(d['windows']) if r['squared_RMS_interval'] is not None and r['family']=='ALL_LONGER_REAL_LENGTHS_ALL_STARTS' and r['duration_boundary_cycles']=='1');b=next(i for i,r in enumerate(d['decisions']) if r['query_id']==d['queries'][q]['query_id'] and r['duration_boundary_cycles']=='1/4')
    t=next(i for i,r in enumerate(d['thresholds']) if r['real_cycle_cutoff'] is not None and not r['real_cutoff_inclusive']);finite=next(i for i,r in enumerate(d['thresholds']) if r['minimum_integer_units'] is not None);gap=next(i for i,r in enumerate(d['thresholds']) if r['status']=='NO_FINITE_THRESHOLD_FROM_PARENT_ENCLOSURE')
    mutations=[('missing-query',lambda d:d['queries'].pop()),('missing-window',lambda d:d['windows'].pop()),('missing-budget-role',lambda d:d['decisions'].pop()),('missing-threshold',lambda d:d['thresholds'].pop()),
        ('source-fingerprint-forgery',lambda d:d['queries'][q].update(accepted_parent_query_sha256='0'*64)),('outside-domain-promoted',lambda d:d['queries'][outside].update(source_domain_status='computed_within_declared_1D_domain')),
        ('half-coefficient-erased',lambda d:d['queries'][q].update(H_upper='0')),('tail-reference-term-erased',lambda d:d['queries'][q].update(B_upper=d['queries'][q]['H_upper'])),
        ('tail-normalizer-treated-exact',lambda d:d['windows'][w].update(reference_sine_mean_factor_interval=['1','1'])),('tail-quantifier-forked',lambda d:d['windows'][w].update(duration_semantics='EXACT_MODEL_LENGTH')),
        ('quarter-window-false-pass',lambda d:d['decisions'][b].update(status='SHIFTED_RMS_BUDGET_CERTIFIED')),('strict-refutation-endpoint-closed',lambda d:d['thresholds'][t].update(real_cutoff_inclusive=True)),
        ('nonminimal-registered-integer',lambda d:d['thresholds'][finite].update(minimum_integer_units=d['thresholds'][finite]['minimum_integer_units']+1)),('parent-gap-invented-horizon',lambda d:d['thresholds'][gap].update(minimum_integer_units=1)),
        ('phase-control-erased',lambda d:d['phase_controls'][0].update(squared_RMS_interval=['0','0'])),('physical-validation-promoted',lambda d:d.update(physical_validation=True)),
        ('unavailable-query-promoted',lambda d:d['queries'][unavailable].update(accepted_parent_status='CONDITIONAL_SHIFTED_WINDOW_BOUND')),('budget-denominator-forgery',lambda d:d['counts'].update(budget_roles=7487))]
    checks=[]
    def rejected(name,fake):
        try:audit.verify(fake,FREEZE,STUDY)
        except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'shifted_window_certificate_refused','message':str(e)}]})
        else:raise AssertionError('complete scientific corruption admitted:'+name)
    for name,mutate in mutations:
        fake=copy.deepcopy(d);mutate(fake);rejected(name,fake)
    # All dependent windows,decisions,cutoffs and counts are regenerated coherently
    # under an understated constant. No source or frozen code is changed on disk.
    import kernel
    import study
    original=kernel.coefficients
    def understated(*args,**kwargs):
        h,b,beta=original(*args,**kwargs);return h/2,b/2,beta
    try:
        kernel.coefficients=understated;fake=record.pack(study.execute(record.checked(FREEZE),FREEZE))
    finally:kernel.coefficients=original
    rejected('coherently-understated-all-coefficients',fake)
    result={'status':'PASS','positive_complete_audit':True,'complete_report_refusals':len(checks),'coherent_understated_recipe_refused':True,'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'audit_sha256':AUDIT};path=OUT/'shifted-window-negative.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_refusals':len(checks),'coherent_understated_recipe_refused':True})
def contracts(check=False):
    from research_contracts import validate,verify_payloads
    p=record.checked(FREEZE);record.parent(p);path=OUT/'shifted-window-fnd.json';created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat();refs=['urn:sha256:'+FREEZE]+['urn:sha256:'+s['sha256'] for _,s in sorted(p['sources'].items())]
    prefix='successors/shifted-window-v1/';payloads=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('derivation',prefix+'derivation.md'),('analysis','docs/results/2026/11-21/shifted-window-analysis.json')]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=p['units']:found+=[{'code':'shifted_window_units','path':'units'}]
        if obj['provenance']['source_refs']!=refs:found+=[{'code':'shifted_window_source_graph','path':'provenance.source_refs'}]
        return found
    artifacts=[];checks=[];graph=[]
    for label,payload in payloads:
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:shifted-window:1.0.0:'+label,'project_id':'AE-03','artifact_type':'ConditionalBeamObservationWindow','producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/shifted-window/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':p['units'],'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':refs,'parent_artifact_ids':[]},'limitations':['Same authored undamped fixed-spin beam,zero incremental initial state and below-first-mode sinusoidal source load. No measured geometry,material,support,forcing,initial-state,damping or clock qualification.','Fixed exact lengths and all longer real lengths have different reference-energy bounds. Universal start/duration claims follow from the written theorem,not phase samples;initial conditions are not reset at observation start.','Energy-norm relative RMS is not instantaneous error,physical stress,fatigue,life or rotor failure. Conservative timing cutoffs are not actual minimum physical observation times or sharp phase suprema.','Accepted old norms,continuum separation,true-pi and period certificates are reused. Old rational pi_token operator,source exclusions,missing values and unresolved budgets remain;no old beam solve or source-domain promotion.','Primary/audit share Fraction,source IO and model theory. No formal proof checker,independent human/physical confirmation,native/consumer admission,hardware,spinup,aeroelasticity or operating authority.']}
        assert not errors(obj),errors(obj);target=OUT/('shifted-window-'+label+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['duration_cycles']='s'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
        if label=='study':
            for kind in ['missing','foreign','reordered']:
                fake=copy.deepcopy(obj)
                if kind=='missing':fake['provenance']['source_refs']=refs[:-1]
                elif kind=='foreign':fake['provenance']['source_refs'][-1]='urn:sha256:'+'0'*64
                else:fake['provenance']['source_refs']=list(reversed(refs))
                found=errors(fake);assert found;graph.append({'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'tamper_refusals':len(checks),'source_reference_graph_refusals':len(graph),'checks':checks,'source_reference_graph_checks':graph,'new_measurements':0,'new_empirical_source_bodies':0,'physical_validation':False,'FND_source_changed':False}
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'tamper_refusals':len(checks),'source_reference_graph_refusals':len(graph)})
if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('mode',choices=['negative','contracts']);c.add_argument('--check',action='store_true');a=c.parse_args();globals()[a.mode](a.check)
