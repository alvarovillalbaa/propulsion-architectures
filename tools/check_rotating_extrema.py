"""Actual score/tape domain refusals and derived unit-bound artifact transport."""
import argparse
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime,timezone
import io
from pathlib import Path
import sys

from analyze_rotating_extrema import record,OWNER,STAGE,OUT,FREEZE
import audit as domain


def negative(check):
    base=record.load(STAGE/'results/study.json');pin=record.sha(STAGE/'results/study.json')
    _,tapes=record.read_tape(STAGE/'results/operators.json.gz')
    with redirect_stdout(io.StringIO()):domain.audit(FREEZE,pin)
    def nonzero(r):return next(x for x in r['rows'] if x['rpm'] and x['status']=='CERTIFIED_ENDPOINTS')
    def bad_width(r):
        row=nonzero(r);field='minimum_width_status'
        row[field]='WITHIN_NUMERICAL_WIDTH_TARGET' if row[field]=='UNRESOLVED_NUMERICAL_WIDTH' else 'UNRESOLVED_NUMERICAL_WIDTH'
    mutations=[
        ('drop_score',lambda r,t:r['rows'].pop()),('drop_operator',lambda r,t:t.pop()),
        ('false_minimum_upper',lambda r,t:nonzero(r)['minimum_interval_m'].__setitem__(1,'-1')),
        ('false_maximum_lower',lambda r,t:nonzero(r)['maximum_interval_m'].__setitem__(0,'999')),
        ('false_width_pass',lambda r,t:bad_width(r)),
        ('erase_zero_speed_response',lambda r,t:r['rows'][0].update(minimum_interval_m=['0','0'])),
        ('false_source_cap_class',lambda r,t:r['rows'][0].update(source_status='INFEASIBLE_CAP_MOMENTS')),
        ('false_operator_node',lambda r,t:t[0]['lower_tension']['nodes'].__setitem__(1,['999','999'])),
        ('false_tension_layer',lambda r,t:t[0]['lower_tension']['cells'][0].update(N='0')),
        ('false_operator_mesh',lambda r,t:t[0].update(mesh=32)),
        ('claim_physical_validation',lambda r,t:r.update(physical_validation=True)),
        ('hide_shared_arithmetic',lambda r,t:r.update(shared_interval_arithmetic_and_layer_primitives=False))]
    checks=[]
    for name,mutate in mutations:
        changed,altered=deepcopy(base),deepcopy(tapes);mutate(changed,altered)
        try:
            with redirect_stdout(io.StringIO()):domain.audit(FREEZE,pin,supplied=changed,supplied_tape=altered)
        except ValueError as exc:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'rotating_extrema_domain_refused','reason':str(exc)}]})
        else:raise ValueError('forged whole report/tape accepted:'+name)
    result={'status':'PASS','positive_baseline_verified':True,'complete_report_or_tape_corruptions_refused':12,
        'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':pin,
        'scope':'In-memory whole-domain mutations after trusted original report/tape pins;separate from raw-byte integrity and physical validation.'}
    path=OUT/'rotating-extrema-negative.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.exclusive(path,result)
    print({'status':'PASS','report_or_tape_refusals':12})


def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);target=OUT/'rotating-extrema-fnd.json'
    created=record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
        'audit':STAGE/'results/audit.json','operators':STAGE/'results/operators.json.gz',
        'analysis':OUT/'rotating-extrema-analysis.json','final':OUT/'rotating-extrema-final.csv'}
    units={'length':'m','deflection':'m','force':'N','root_moment':'N*m','rigidity':'N*m2','line_load':'N/m','rotation':'rpm','shape_ratio':'1'}
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'rotating_extrema_units_differ'}]
        return found
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:rotating-extrema:1.0.0:'+name,'project_id':'AE-03',
            'artifact_type':'CertifiedConditionalRotatingTipExtrema','producer_version':'sha256:'+FREEZE,
            'payload_schema':'ae03/rotating-extrema/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),
            'payload_sha256':record.sha(path),'units':dict(units),'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':[
                'Same eight authored source cases and40load classes at0,1500,3000RPM;280score rows retain refinements/refusals and120final views. Three source outside-domain cases remain.',
                'Step-tension comparison and directed positive-series layer arithmetic enclose the stated static operator;not physical uncertainty,actual rotor feasibility or a sampled error estimate.',
                'Thirty distinct paired operators/60stepBVPs share exact geometry where applicable without merging case/body loads. Uncapped atom extrema remain relaxed limits,not ordinary-density attained loads.',
                '151final endpoint widths miss the authored1percent numerical screen;all remain unresolved. Relative load-shape contrasts are conditional model findings,not material rankings.',
                'The audit separately parses source mass/load,assembles grids and eliminates backwards. Directed arithmetic and analytic primitives are explicitly shared;no independent arithmetic library,formal proof checker or new physical measurement.',
                'Fourteen comparisons reuse old continuum references under explicit50Nnormalization and the inherited finite pi model. No independent specimen or empirical confirmation.',
                'No aerodynamic feedback,extension-dependent tension,dynamics,qualified strength/fatigue,material,installed rotor,aircraft,native/consumer,hardware,publication or operating authority.',
                'Earlier source/outcomes/failures remain immutable;source export/fresh installation storage-gated;recovered laptop data not inspected or merged.']}
        found=errors(obj)
        if found:raise ValueError(found)
        artifact=OUT/('rotating-extrema-'+name+'.artifact.json')
        if check:assert artifact.read_bytes()==record.encoded(obj)
        else:record.exclusive(artifact,obj)
        artifacts.append({'path':artifact.name,'sha256':record.sha(artifact)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['deflection']='W'
            found=errors(fake)
            if not found:raise ValueError('FND tamper accepted')
            checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':21,
        'checks':checks,'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.exclusive(target,result)
    print({'status':'PASS','FND_artifacts':7,'tamper_refusals':21})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true')
    a=p.parse_args();globals()[a.mode](a.check)
