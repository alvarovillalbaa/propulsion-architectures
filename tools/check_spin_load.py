"""Whole report domain controls and derived-only FND transport."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys

from analyze_spin_load import record,OWNER,STAGE,OUT,FREEZE
import audit as domain


def negative(check):
    base=record.load(STAGE/'results/study.json');pin=record.sha(STAGE/'results/study.json')
    domain.audit(FREEZE,pin)
    mutations=[
        ('drop_order_slot',lambda r:r['source_interval_comparisons'].pop()),
        ('change_source_interval',lambda r:r['source_interval_comparisons'][2]['slow_interval'].__setitem__(0,'999')),
        ('false_order_status',lambda r:r['source_interval_comparisons'][2].update(status='EXACT_EQUALITY')),
        ('false_gap',lambda r:r['source_interval_comparisons'][2]['slow_minus_fast'].__setitem__(0,'0')),
        ('drop_load_class',lambda r:r['source_load_class_transport'].pop()),
        ('claim_spinning_endpoint',lambda r:r['source_load_class_transport'][0].update(new_spinning_endpoint_values_evaluated=True)),
        ('false_prestress',lambda r:r['prestress_hypotheses'][0]['cells'][0]['N_over_Omega2_local_coefficients'].__setitem__(0,'0')),
        ('false_stiffness',lambda r:r['prestress_hypotheses'][0]['cells'][0].update(EI_N_m2='1')),
        ('erase_source_domain',lambda r:r['prestress_hypotheses'][2].update(inherited_domain_status='computed_within_declared_1D_domain')),
        ('erase_counterexample',lambda r:r['increasing_tension_counterexample'].update(split_minus_central='0')),
        ('claim_new_solves',lambda r:r.update(new_continuum_solves=6)),
        ('claim_physical_validation',lambda r:r.update(physical_validation=True))]
    checks=[]
    for name,mutate in mutations:
        fake=deepcopy(base);mutate(fake)
        try:domain.audit(FREEZE,pin,supplied=fake)
        except ValueError as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'spin_load_domain_refused','reason':str(e)}]})
        else:raise ValueError('forged report accepted:'+name)
    result={'status':'PASS','positive_baseline_verified':True,'complete_report_corruptions_refused':12,'checks':checks,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':pin,
        'scope':'In-memory domain tests after trusted original file pins;not a substitution for raw-byte integrity or formal proof.'}
    path=OUT/'spin-load-negative.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.exclusive(path,result)
    print({'status':'PASS','report_refusals':12})


def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE)
    target=OUT/'spin-load-fnd.json';created=record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
        'audit':STAGE/'results/audit.json','analysis':OUT/'spin-load-analysis.json','orders':OUT/'spin-load-orders.csv'}
    units={'length':'m','deflection':'m','slope':'rad','root_moment':'N*m','rotation':'rpm','rigidity':'N*m2','tension':'N'}
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'spin_load_units_differ'}]
        return found
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:spin-load-order:1.0.0:'+name,'project_id':'AE-03',
            'artifact_type':'ConditionalStaticCentrifugalLoadOrder','producer_version':'sha256:'+FREEZE,
            'payload_schema':'ae03/spin-load-order/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),
            'payload_sha256':record.sha(path),'units':dict(units),'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':[
                'Written theorem for static straight radial tensile beam;positive piecewise EI and continuous nonincreasing N for convex influence. No formal proof checker.',
                'Same eight authored source cases and40load classes;three outside-domain source cases remain. No new spinning optimal endpoint values are evaluated.',
                'Six old continuum references and786stored interval comparisons are reused;sampled signs illustrate the theorem without proving it. Zero new continuum solves or physical measurements.',
                'An exact ordinary-density increasing-tension counterexample limits the convexity claim. Nonnegative N alone is insufficient.',
                'Pointwise slope/deflection and root bending order do not order interior or combined axial/bending stress or establish physical qualification.',
                'Source geometry,radial loading,material/metrology and cap identification remain unsupported for actual rotor use. No native/consumer,aircraft,hardware,publication or operating authority.',
                'Earlier results/failures are immutable;source export/fresh installation storage-gated;recovered laptop data unmerged.']}
        found=errors(obj)
        if found:raise ValueError(found)
        artifact=OUT/('spin-load-'+name+'.artifact.json')
        if check:assert artifact.read_bytes()==record.encoded(obj)
        else:record.exclusive(artifact,obj)
        artifacts.append({'path':artifact.name,'sha256':record.sha(artifact)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['deflection']='N'
            found=errors(fake)
            if not found:raise ValueError('FND corruption accepted')
            checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':18,
        'checks':checks,'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.exclusive(target,result)
    print({'status':'PASS','FND_artifacts':6,'tamper_refusals':18})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true')
    a=p.parse_args();globals()[a.mode](a.check)
