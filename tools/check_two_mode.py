"""Full-report corruption controls and normalized FND artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/two-mode-inference-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));import record;import audit
FREEZE='6e4e1aab10dd251a42c4031f88bd2026729bdb45b2d93daea11d73efbc41a388'


def negative(check=False):
    original=record.load(STAGE/'results/study.json');audit.verify(original,FREEZE)
    mutations=[('missing-case',lambda d:d['cases'].pop()),('missing-box',lambda d:d['cases'][0]['noise_boxes'].pop()),('missing-vertex',lambda d:d['cases'][0]['noise_boxes'][0]['vertices'].pop()),
        ('source-mode-swap',lambda d:d['cases'][0]['core']['beta_source_intervals'].reverse()),('zero-determinant',lambda d:d['cases'][0]['core'].update(determinant=['0','0'])),
        ('inverse-gain',lambda d:d['cases'][0]['core']['inverse_jacobian'][0].__setitem__(0,['0','0'])),
        ('family-derivative',lambda d:d['cases'][0]['core'].update(second_log_frequency_prime_fixed_pair=['0','0'])),
        ('radius-erasure',lambda d:d['cases'][0]['noise_boxes'][0]['parameter_radius_bounds'].__setitem__(0,['0','0'])),
        ('vertex-erasure',lambda d:d['cases'][0]['noise_boxes'][0]['vertices'][0]['parameter_delta'].__setitem__(0,['0','0'])),
        ('step-classification',lambda d:d['cases'][0]['noise_boxes'][0].update(step_size_diagnostic='UNRESOLVED')),
        ('negative-mu-hidden',lambda d:next(v for r in d['cases'] for b in r['noise_boxes'] for v in b['vertices'] if v['root_inertia_step_status']=='NEGATIVE_MU').update(root_inertia_step_status='NONNEGATIVE_MU')),
        ('physical-promotion',lambda d:d.update(material_parameters_identified=True))]
    checks=[]
    for label,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake)
        try:audit.verify(fake,FREEZE)
        except (AssertionError,ValueError,KeyError) as e:checks.append({'case':label,'rejected':True,'exception_type':type(e).__name__})
        else:raise AssertionError('forgery accepted:'+label)
    result={'status':'PASS','complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json')}
    path=OUT/'two-mode-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'two-mode-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/two-mode-inference-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-19/two-mode-analysis.json')]
    units={k:'1' for k in ['support_ratio','root_inertia_ratio','differential_log_readout','differential_log_rigidity','differential_log_stiffness','additive_inertia_step','Jacobian','inverse_Jacobian']}
    checks=[];artifacts=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'two_mode_differential_units','path':'units'}]
        return found
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:two-mode-inference:1.0.0:'+label,'project_id':'AE-03','artifact_type':'StationaryModalInferenceEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/two-mode-inference/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':units,'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['Two exposed modes from35authored stationary root-spring/inertia cases;known rod geometry,mass and correct mode labels. No new physical observations or material fitting.',
                'Positive determinant and fixed-pair monotonicity give exact-model uniqueness if a compatible triple exists. Arbitrary readout consistency,unknown mode labels/geometry,nonlinear noisy inversion and model discrepancy remain unresolved.',
                'All parameters/readouts are normalized ratios or differential-log coordinates. Linear box radii and the0.01step diagnostic are not finite nonlinear uncertainty or physical acceptance. Negative-mu tangent vertices remain unmodified.',
                'No spinning blade,damping,warping,full rotor coupling,strength,fatigue,material qualification or operating authority. All parent ambiguity witnesses,numerical failures and source outcomes remain unchanged.',
                'FND validates structure,payload identity and units,not a formal theorem,independent scientific review or physical applicability.']}
        assert not errors(obj),errors(obj);path=OUT/('two-mode-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['differential_log_rigidity']='Pa'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_observation_dataset_claimed':False,'physical_validation':False,'nonlinear_noise_inverse_enclosed':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
