"""Correlated-box report forgeries and normalized FND evidence boundaries."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/modal-box-interior-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));import records;import audit
from analyze_modal_box_interior import FREEZE,STUDY


def negative(check=False):
    assert records.sha(STAGE/'results/study.json')==STUDY;original=records.load(STAGE/'results/study.json');audit.verify(original,FREEZE)
    mutations=[('missing-box',lambda d:d['boxes'].pop()),
        ('erased-parent-corner',lambda d:next(r for r in d['boxes'] if r['incompatible_corner_ids']).update(incompatible_corner_ids=[])),
        ('forged-parent-vertex-digest',lambda d:d['boxes'][0].update(parent_vertices_sha256='0'*64)),
        ('zero-critical-ratio',lambda d:d['critical'].update(ratio_interval=['0','0'])),
        ('false-stationarity',lambda d:d['critical'].update(stationarity_residual=['1','1'])),
        ('false-negative-interior',lambda d:next(r for r in d['boxes'] if r['parent_status']=='INTERIOR_NOT_CERTIFIED').update(status='HAS_INCOMPATIBLE_CRITICAL_READING')),
        ('wrong-face-ratio',lambda d:d['boxes'][0].update(ratio_at_q2_max_max_interval=['1','1'])),
        ('hidden-legacy-sharing',lambda d:d.update(parent_independent_auditor_reused_by_both=False)),
        ('empty-inverse-promotion',lambda d:d['boxes'][0].update(empty_parameter_inverse_set_claimed=True)),
        ('counterexample-interior-promotion',lambda d:d['corners_only_counterexample'].update(critical_interior_readout_incompatible=False)),
        ('counterexample-source-forgery',lambda d:d['corners_only_counterexample']['endpoints'][0].update(source_case_sha256='0'*64)),
        ('physical-material-promotion',lambda d:d.update(material_parameters_identified=True))]
    checks=[]
    for label,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake)
        try:audit.verify(fake,FREEZE)
        except (AssertionError,ValueError,KeyError) as e:checks.append({'case':label,'rejected':True,'exception_type':type(e).__name__})
        else:raise AssertionError('forgery accepted:'+label)
    result={'status':'PASS','complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':records.sha(Path(__file__)),'study_sha256':STUDY}
    path=OUT/'modal-box-interior-negative-reports.json'
    if check:assert path.read_bytes()==records.encoded(result)
    else:records.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    records.checked(FREEZE);receipt=OUT/'modal-box-interior-fnd.json';created=records.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/modal-box-interior-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-19/modal-box-interior-analysis.json')]
    units={k:'1' for k in ['critical_kappa','critical_beta','critical_squared_mode','critical_ratio','critical_signature','normalized_compliance','normalized_squared_frequency','readout_factor']}
    checks=[];artifacts=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'modal_box_interior_normalized_units','path':'units'}]
        return found
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:modal-box-interior:1.0.0:'+label,'project_id':'AE-03','artifact_type':'CorrelatedModalReadoutBoxEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/modal-box-interior/'+label+'/1.0.0','payload_path':payload,'payload_sha256':records.sha(OWNER/payload),'units':units,'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['Conditional stationary uniform-rod model with known geometry/polar mass,correct mode labels,positive stiffness and nonnegative root inertia. Critical coordinates are correlated dimensionless model constants,not material properties.',
                'All70exposed boxes and560prior corner decisions remain;every source box contains a physical source center. Universal readout consistency permits a different parameter triple per reading and does not imply one triple fits all readings or a complete inverse/noise set.',
                'The immutable parent independent auditor is reused by both new paths for legacy premises. Only new critical-root/interior arithmetic has separate Decimal180verification;the continuum proof is shared and no proof assistant is claimed.',
                'An authored one-dimensional normalized box has physical endpoints and an incompatible interior. Its numerical point enclosures are not physical error boxes,measurements,holdout observations or a source-box failure.',
                'No physical error coverage,G/K/Jrootcalibration,spin/aeroelastic/strength/fatigue qualification,hardware or operating authority. Source export/fresh installation remain storage-gated;FND identity checks do not establish applicability.']}
        assert not errors(obj),errors(obj);path=OUT/('modal-box-interior-'+label+'.artifact.json')
        if check:assert path.read_bytes()==records.encoded(obj)
        else:records.write(path,obj)
        artifacts.append({'path':path.name,'sha256':records.sha(path)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['critical_ratio']='Hz'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_observation_dataset_claimed':False,'legacy_parent_auditor_shared':True,'physical_validation':False,'complete_parameter_noise_inverse_enclosed':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==records.encoded(result)
    else:records.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
