"""Whole-report counterexamples and normalized nonlinear-modal FND artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/modal-consistency-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));import record;import audit
from analyze_modal_consistency import FREEZE,pins


def negative(check=False):
    study,_=pins();assert record.sha(STAGE/'results/study.json')==study;original=record.load(STAGE/'results/study.json');audit.verify(original,FREEZE)
    mutations=[('missing-source-case',lambda d:d['source_cases'].pop()),('missing-vertex',lambda d:d['vertices'].pop()),('missing-box',lambda d:d['boxes'].pop()),
        ('missing-boundary',lambda d:d['boundaries'].pop(next(iter(d['boundaries'])))),
        ('forged-source-signature',lambda d:d['source_cases'][0].update(S0_interval=['0','0'])),
        ('false-vertex-admission',lambda d:next(v for v in d['vertices'] if v['status'].startswith('NO_')).update(status='PHYSICAL_UNIQUE')),
        ('scale-rigidity-forgery',lambda d:next(v for v in d['vertices'] if v['exact_scale_parameters'] is not None)['exact_scale_parameters'].update(rigidity_over_source='0')),
        ('zero-massless-boundary',lambda d:next(iter(d['boundaries'].values())).update(massless_T_interval=['0','0'])),
        ('collapsed-massless-root',lambda d:next(iter(d['boundaries'].values())).update(massless_first_beta_interval=['0','0'])),
        ('unproved-interior-promotion',lambda d:next(b for b in d['boxes'] if b['status']=='INTERIOR_NOT_CERTIFIED').update(status='ALL_READOUTS_PHYSICAL_CERTIFIED')),
        ('empty-inverse-promotion',lambda d:d['boxes'][0].update(empty_parameter_set_claimed=True)),
        ('physical-material-promotion',lambda d:d.update(material_parameters_identified=True))]
    checks=[]
    for label,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake)
        try:audit.verify(fake,FREEZE)
        except (AssertionError,ValueError,KeyError) as e:checks.append({'case':label,'rejected':True,'exception_type':type(e).__name__})
        else:raise AssertionError('forgery accepted:'+label)
    result={'status':'PASS','complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':study}
    path=OUT/'modal-consistency-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'modal-consistency-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/modal-consistency-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-19/modal-consistency-analysis.json')]
    units={k:'1' for k in ['first_signature_S','second_signature_T','spectral_limit_alpha','modal_coordinate_beta','support_ratio_kappa','root_inertia_ratio_mu','finite_readout_factor','rigidity_ratio','root_stiffness_ratio']}
    checks=[];artifacts=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'modal_consistency_normalized_units','path':'units'}]
        return found
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:modal-consistency:1.0.0:'+label,'project_id':'AE-03','artifact_type':'StationaryModalConsistencyEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/modal-consistency/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':units,'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['Conditional necessary/sufficient readout image of the stationary uniform rod with known geometry/polar mass,positive stiffness and nonnegative root inertia. The continuum image/uniqueness proofs are shared written arguments,not proof-assistant or physical validation.',
                'All35source cases,560finite corners and70boxes remain. The reciprocal C/omega-squared boxes differ from prior differential-log boxes;their sizes are authored sensitivities,not instrument coverage. Source root enclosures are numerical bounds only.',
                'Every box includes a physical source center. An incompatible corner does not imply an empty inverse set,and admitted corners alone do not certify the interior. Five interiors retain insufficient conservative certificates.',
                'All reported signatures,modal coordinates and ratios are dimensionless. No absolute material/support/inertia values,complete parameter uncertainty set,measured calibration,spin/aeroelastic/strength/fatigue qualification,hardware or operating authority follows.',
                'Pinned source spectra,linear diagnostics,equal-two-readout alternatives and all prior failures remain unchanged. FND identity checks do not establish scientific applicability;source export/fresh installation remain storage-gated.']}
        assert not errors(obj),errors(obj);path=OUT/('modal-consistency-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['modal_coordinate_beta']='Hz'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_observation_dataset_claimed':False,'physical_validation':False,'complete_parameter_noise_inverse_enclosed':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
