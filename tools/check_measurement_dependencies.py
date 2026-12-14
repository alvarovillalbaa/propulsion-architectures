"""Complete report mutations and derived-only unit-bound FND01 artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/measurement-dependencies-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_measurement_dependencies import FREEZE,STUDY,AUDIT


def negative(check=False):
    original=record.load(STAGE/'results/study.json');assert audit.verify(original,FREEZE,STUDY)==record.load(STAGE/'results/audit.json')
    mutations=[('missing-source-row',lambda d:d['source_rows'].pop()),('missing-sensitivity-role',lambda d:d['roles'].pop()),
        ('printed-lexeme-forgery',lambda d:d['source_rows'][0]['lexemes'].update(CT='0')),
        ('derived-power-exponent',lambda d:d['factor_cards'][3]['ratio_bounds'].update(CP=['1','1'])),
        ('density-cancellation-erased',lambda d:d['factor_cards'][4]['ratio_bounds'].update(eta=['999/1000','1001/1000'])),
        ('static-efficiency-promotion',lambda d:d['roles'][0]['bounds'].update(eta=['1','1'])),
        ('negative-thrust-erasure',lambda d:next(r for r in d['roles'] if r['domain']=='SIGNED_OUTSIDE_POSITIVE_PROPULSION').update(domain='POSITIVE_THRUST_ADVANCING')),
        ('relaxation-erased',lambda d:d['roles'][0].update(extra_eta_width='1')),
        ('physical-admission-promotion',lambda d:d['roles'][0].update(physical_uncertainty_admission='ADMITTED')),
        ('proxy-corrected-map-promotion',lambda d:d['pitot_proxy'][0].update(actual_corrected_source_eta=True)),
        ('proxy-root-forgery',lambda d:d['pitot_proxy'][0].update(eta0_factor_bounds=['1','1'])),
        ('index-RPM-forgery',lambda d:d['source_index_links'][3].update(anchor_label='9999')),
        ('review-page-forgery',lambda d:d['review_anchor_checks'][0].update(page=1)),
        ('full-raw-reduction-promotion',lambda d:d['limits'].update(complete_raw_reduction_propagated=True)),
        ('physical-errorbar-promotion',lambda d:d['limits'].update(physical_uncertainty_admitted=True)),
        ('denominator-forgery',lambda d:d['counts'].update(sensitivity_roles=1231))]
    checks=[]
    for name,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake)
        try:audit.verify(fake,FREEZE,STUDY)
        except (ValueError,KeyError,TypeError,IndexError,AssertionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'measurement_dependencies_refused','message':str(e)}]})
        else:raise AssertionError('full report corruption admitted:'+name)
    result={'status':'PASS','complete_report_refusals':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'audit_sha256':AUDIT}
    path=OUT/'measurement-dependencies-negative.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_refusals':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'measurement-dependencies-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/measurement-dependencies-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('source-review',prefix+'source-review.json'),
        ('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-21/measurement-dependencies-analysis.json')]
    units={v:'1' for v in ['advance_ratio','thrust_coefficient','power_coefficient','propulsive_efficiency','multiplicative_factor','relative_halfwidth']}
    def errors(obj):
        e=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:e+=[{'code':'measurement_dependency_units','path':'units'}]
        return e
    checks=[];artifacts=[]
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:measurement-dependencies:1.0.0:'+label,'project_id':'AE-03','artifact_type':'ConditionalPropellerReductionSensitivity',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/measurement-dependencies/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':dict(units),'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['Exact authored multiplicative factors on corrected reduced variables V,T,Q,n,rho,D. Shared-derived-power dependencies are retained. No measured error budget,covariance,confidence coverage or per-row calibration is admitted.',
                'Density/diameter cancellation holds at fixed corrected velocity/thrust. Source velocity and fixture-thrust corrections introduce additional dependencies;the full raw reduction is not propagated. Separate uncorrected Pitot proxy is not the source eta.',
                'All9existing curves/154rows/568lexemes retained,including static zero propulsive eta and signed negative-thrust algebraic roles. Exact serialized J*CT/CP and printed eta remain distinct. No physical efficiency interval or static-flow uncertainty qualification.',
                'Four author/institution method/index sources are retained for local analysis. Their retrieval/review does not authenticate specimens or grant redistribution rights. Old corrected data are not corrected again.',
                'Independent arithmetic shares conventions,IO and frozen source review. No independent semantic proof,human metrology review,physical validation,native map,material/RPM causality or operating authority.']}
        assert not errors(obj),errors(obj);path=OUT/('measurement-dependencies-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['propulsive_efficiency']='W'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'tamper_refusals':len(checks),'checks':checks,'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'tamper_refusals':len(checks)})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['negative','contracts']);parser.add_argument('--check',action='store_true');args=parser.parse_args();globals()[args.mode](args.check)
