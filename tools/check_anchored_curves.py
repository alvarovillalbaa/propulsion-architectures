"""Actual cover/primal report forgeries and FND artifact refusal checks."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_anchored_curves import record,STAGE,OUT,FREEZE
import anchor_audit as domain

OWNER=STAGE.parents[1]
def first(r):return next(q for q in r['queries'] if q['enclosure'])
def obstructed(r):return next(j for q in r['queries'] for j in q['jobs'] if j['minimum_p_lower_dual'] and j['minimum_p_lower_dual']['reason']=='IDEAL_POWER_DEFICIT')
def false_minimum(r):
    j=obstructed(r);j['minimum_p_upper']=j['minimum_p_lower'];j['eta_witness']=str(__import__('fractions').Fraction(j['J'])*__import__('fractions').Fraction(j['t'])/__import__('fractions').Fraction(j['minimum_p_lower']))

def negative(check):
    base=record.load(STAGE/'results/study.json');p=record.checked(FREEZE);domain.verify(base,p,FREEZE,Counter())
    mutations=[('missing_query',lambda r:r['queries'].pop()),('missing_anchor',lambda r:first(r)['jobs'].pop()),
        ('false_thrust_anchor',lambda r:first(r)['jobs'][0].update(t='999')),
        ('false_power_anchor',lambda r:first(r)['jobs'][0].update(p='0')),
        ('nonextendable_lower_as_upper',false_minimum),
        ('false_obstruction_point',lambda r:obstructed(r)['minimum_p_lower_dual'].update(J='999')),
        ('false_efficiency',lambda r:first(r)['jobs'][0].update(eta_witness='999')),
        ('false_source_lower',lambda r:first(r)['jobs'][0].update(minimum_p_lower='-1')),
        ('false_enclosure_lower',lambda r:first(r)['enclosure'].update(lower='999')),
        ('false_gap',lambda r:first(r)['enclosure'].update(gap='0')),
        ('false_count',lambda r:r['counts'].update(anchor_jobs=0)),
        ('physical_promotion',lambda r:r['limits'].update(physical_validation=True))]
    checks=[]
    for name,mutate in mutations:
        fake=deepcopy(base);mutate(fake)
        try:domain.verify(fake,p,FREEZE,Counter())
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'anchored_curve_certificate_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged report admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'positive_baseline_verified':True,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),'scope':'Actual anchored source geometry,complete gate and strict nonextension verifier;not physical model validity or source authenticity.'}
    target=OUT/'anchored-curves-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'anchored-curves-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json','audit':STAGE/'results/audit.json','analysis':OUT/'anchored-curves-analysis.json'}
    units={k:'1' for k in ['advance_ratio','thrust_coefficient','power_coefficient','efficiency','coefficient_allowance','slope_cap','anchor_power_coefficient']}
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'dimensionless_anchored_curves_units'}]
        return found
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:anchored-curves:1.0.0:'+name,'project_id':'AE-03','artifact_type':'ConditionalAnchoredCurveExtension',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/anchored-curves/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same six exposed UIUC sweeps and106signed source rows;no new measurement,source acquisition or untouched holdout.',
                'Fixed printed J centers,printing hypotheses and authored regularity/error caps;not calibrated metrology,physical uncertainty,specimen identity or RPM/material intervention.',
                'Ideal axial-disk power AND globally strictly positive CP;distinct from the closed nonnegative gate parent. Necessary model consistency,not a realized propeller.',
                'Fixed-anchor extremal cone theorem determines extension existence. Minimum CP brackets hold for each specified J,CT;three declared seed rules are not a global optimization over all anchors.',
                'Accepted parent upper relaxation is reused. Every reported lower bound has a complete anchored extension,strict positive power and actual rational efficiency. Source/cone/gate proofs and legacy arithmetic are reused;new constructor/optimizer is not imported by audit;written theorem shared.',
                'No exact whole-curve supremum,physical validation,native component map,aircraft,installed-system,hardware,publication or operating authority. Source rights/metrology and fresh installation remain unresolved.']}
        assert not errors(obj),errors(obj);target=OUT/('anchored-curves-'+name+'.artifact.json')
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
