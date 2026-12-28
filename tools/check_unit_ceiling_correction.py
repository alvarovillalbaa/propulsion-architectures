"""Actual cover/primal report forgeries and FND artifact refusal checks."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_unit_ceiling_correction import record,STAGE,OUT,FREEZE
import unit_audit as domain

OWNER=STAGE.parents[1]
def first(r):return next(q['certificate'] for q in r['queries'] if q['status']=='UNIT_SUPREMUM_NOT_ATTAINED')

def negative(check):
    base=record.load(STAGE/'results/study.json');p=record.checked(FREEZE);domain.verify(base,p,FREEZE,Counter())
    mutations=[('missing_query',lambda r:r['queries'].pop()),
        ('false_anchor',lambda r:first(r).update(J='999')),
        ('false_majorant',lambda r:first(r).update(K='0')),
        ('false_parameter_cap',lambda r:first(r).update(t_max='999')),
        ('zero_limit_admitted',lambda r:first(r).update(zero_limit_in_strict_class=True)),
        ('unit_attainment',lambda r:first(r).update(supremum_attained=True)),
        ('false_exact_supremum',lambda r:first(r).update(exact_supremum='2')),
        ('missing_sample',lambda r:first(r)['sample_witnesses'].pop()),
        ('false_sample_power',lambda r:first(r)['sample_witnesses'][0].update(p='0')),
        ('false_efficiency',lambda r:first(r)['sample_witnesses'][0].update(anchor_eta='1')),
        ('false_count',lambda r:r['counts'].update(continuous_family_certificates=0)),
        ('physical_promotion',lambda r:r['limits'].update(physical_validation=True))]
    checks=[]
    for name,mutate in mutations:
        fake=deepcopy(base);mutate(fake)
        try:domain.verify(fake,p,FREEZE,Counter())
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'unit_supremum_certificate_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged report admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'positive_baseline_verified':True,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),'scope':'Actual source,closed-limit,continuum parameters,positive support and nonattainment readbacks;not physical validity.'}
    target=OUT/'unit-ceiling-correction-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'unit-ceiling-correction-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json','audit':STAGE/'results/audit.json','analysis':OUT/'unit-ceiling-correction-analysis.json'}
    units={k:'1' for k in ['advance_ratio','thrust_coefficient','power_coefficient','efficiency','coefficient_allowance','slope_cap','anchor_power_coefficient']}
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'dimensionless_anchored_curves_units'}]
        return found
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:unit-ceiling:1.0.1:'+name,'project_id':'AE-03','artifact_type':'ConditionalUnitSupremumNotAttained',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/unit-ceiling/'+name+'/1.0.1','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same432source queries,six exposed UIUC sweeps and106signed rows. No new observations or untouched holdout.',
                'Targets only21accepted unit upper ceilings;317incompatible and94strict-subunit cases are retained. Error/slope classes and printed J centers are authored assumptions,not metrology or material attribution.',
                'Continuous positive-load theorem proves supremum1 only for certified targets. Each individual curve has a maximum strictly below1. The zero-power limit is outside the admitted class.',
                'Five finite witnesses supplement the complete continuous-t proof;they do not establish it by sample inference. Useful thrust and shaft power vanish in the limit.',
                'Version1.0.1 preserves the frozen original numerical sign refusal. Exact rational/quadratic-surd primary correction and separate Bernstein audit use unchanged source classes and acceptance conditions. Written theory and accepted source/cone arithmetic are shared,not a formal proof checker.',
                'No exact strict-subunit optima,physical efficiency validation,native component map,aircraft,installed-system,hardware,publication or operating authority. Source rights/metrology and fresh installation remain unresolved.']}
        assert not errors(obj),errors(obj);target=OUT/('unit-ceiling-correction-'+name+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['efficiency']='W'
            found=errors(fake);assert found;checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':15,'checks':checks,'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','FND_artifacts':5,'tamper_refusals':15})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.action](a.check)
