"""Actual full-report forgeries and FND dimensionless artifact checks."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_momentum_admission import record,STAGE,OUT,FREEZE
import momentum_audit as domain

OWNER=STAGE.parents[1]
def badjob(r):return next(j for q in r['queries'] for j in q['jobs'] if j['base_gate']=='VIOLATION')
def goodquery(r):return next(q for q in r['queries'] if q['status']=='COMPATIBLE')

def negative(check):
    base=record.load(STAGE/'results/study.json');p=record.checked(FREEZE);domain.verify(base,p,FREEZE,Counter())
    mutations=[('missing_query',lambda r:r['queries'].pop()),('missing_corner',lambda r:goodquery(r)['jobs'].pop()),
        ('wrong_envelope',lambda r:goodquery(r)['jobs'][0].update(T='T_hi')),
        ('false_upper_shift',lambda r:badjob(r).update(delta_upper='0')),
        ('false_lower_witness',lambda r:badjob(r)['lower_witness'].update(J='999')),
        ('false_source_slack',lambda r:badjob(r).update(source_upper_slack='999')),
        ('missing_support',lambda r:goodquery(r)['jobs'][0]['upper_certificate'].update(complete_cells=0)),
        ('false_quantifier',lambda r:goodquery(r)['quantifiers'].update(exists_T_exists_P=not goodquery(r)['quantifiers']['exists_T_exists_P'])),
        ('false_count',lambda r:r['counts'].update(compatible=0)),
        ('physical_promotion',lambda r:r['limits'].update(physical_validation=True)),
        ('native_admission',lambda r:r['limits'].update(native_component_map_admitted=True)),
        ('false_gate',lambda r:badjob(r).update(base_gate='PASS'))]
    checks=[]
    for name,mutate in mutations:
        fake=deepcopy(base);mutate(fake)
        try:domain.verify(fake,p,FREEZE,Counter())
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'momentum_certificate_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged report admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'positive_baseline_verified':True,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),'scope':'Actual continuous-domain gate/discrepancy verifier;not physical model validity or data authenticity.'}
    target=OUT/'momentum-admission-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'momentum-admission-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json','audit':STAGE/'results/audit.json','analysis':OUT/'momentum-admission-analysis.json'}
    units={k:'1' for k in ['advance_ratio','thrust_coefficient','power_coefficient','uniform_power_coefficient_discrepancy','coefficient_allowance','slope_cap']}
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'dimensionless_momentum_units'}]
        return found
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:momentum-admission:1.0.0:'+name,'project_id':'AE-03','artifact_type':'ConditionalIdealDiskAdmission',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/momentum-admission/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same six exposed UIUC bodies and106signed source rows;no new measurement,source acquisition or untouched holdout.',
                'Fixed printed J centers,printing hypotheses and authored regularity/error caps. No physical metrology,coordinate uncertainty,authenticated specimen or RPM/material intervention.',
                'Steady incompressible unbounded axial ideal disk,no swirl. Necessary power consistency only;gate allows zero CP for nonpositive signed thrust and differs from strict-positive efficiency contract.',
                'Whole-function existence/all-pair results use complete feasible cone extrema. Uniform CP discrepancy is not physical uncertainty or a hardware power recommendation.',
                'Accepted parent source and cone proofs are reused by hash. New primary cubic stationary-point oracle and separate Bernstein audit share written theory;no formal proof checker.',
                'No sharp new efficiency bounds,native component map,aircraft,installed-system,physical validation,hardware,publication or operating authority. Source rights/metrology and fresh installation remain unresolved.']}
        assert not errors(obj),errors(obj);target=OUT/('momentum-admission-'+name+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['power_coefficient']='W'
            found=errors(fake);assert found;checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':15,'checks':checks,'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','FND_artifacts':5,'tamper_refusals':15})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.action](a.check)
