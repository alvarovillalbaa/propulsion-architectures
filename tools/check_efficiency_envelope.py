"""Domain certificate forgeries and FND metadata refusal checks."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_efficiency_envelope import record,STAGE,OUT,FREEZE
import peak_audit as domain

OWNER=STAGE.parents[1]
def all_queries(r):return [q for f in r['families'] for c in f['caps'] for q in c['queries']]

def negative(check):
    base=record.load(STAGE/'results/study.json');p=record.checked(FREEZE);domain.verify(base,p,FREEZE,Counter())
    mutations=[('missing_family',lambda r:r['families'].pop()),('missing_cap',lambda r:r['families'][0]['caps'].pop()),
        ('missing_query',lambda r:r['families'][0]['caps'][0]['queries'].pop()),
        ('false_cone',lambda r:r['families'][0]['caps'][0]['envelopes']['T_lo'][0].__setitem__(3,'999')),
        ('missing_cone_piece',lambda r:r['families'][0]['caps'][0]['envelopes']['P_hi'].pop()),
        ('false_peak_upper',lambda r:next(q for q in all_queries(r) if q['status']=='FINITE_PEAK_RANGE')['maximum_peak'].update(upper='0')),
        ('false_peak_probe',lambda r:next(q for q in all_queries(r) if q['status']=='FINITE_PEAK_RANGE')['minimum_peak']['witness'].update(value='999')),
        ('false_pole',lambda r:next(q for q in all_queries(r) if q['status']=='UNBOUNDED_PEAK_SUPREMUM')['unbounded_witness'].update(power_lower='1')),
        ('false_compatibility',lambda r:next(q for q in all_queries(r) if q['status']=='INCOMPATIBLE').update(status='FINITE_PEAK_RANGE')),
        ('physical_promotion',lambda r:r['limits'].update(physical_validation=True)),
        ('coordinate_promotion',lambda r:r['limits'].update(coordinate_uncertainty_propagated=True)),
        ('native_admission',lambda r:r['limits'].update(native_component_map_admitted=True))]
    checks=[]
    for name,mutate in mutations:
        fake=deepcopy(base);mutate(fake)
        try:domain.verify(fake,p,FREEZE,Counter())
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'efficiency_certificate_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged report admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'positive_baseline_verified':True,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),'scope':'Actual cone/peak domain verifier;not physical model validity or data authenticity.'}
    target=OUT/'efficiency-envelope-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'efficiency-envelope-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json','audit':STAGE/'results/audit.json','analysis':OUT/'efficiency-envelope-analysis.json'}
    units={k:'1' for k in ['advance_ratio','thrust_coefficient','power_coefficient','efficiency','coefficient_allowance','slope_cap']}
    def errors(obj):
        result=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:result+=[{'code':'dimensionless_efficiency_units'}]
        return result
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:efficiency-envelope:1.0.0:'+name,'project_id':'AE-03','artifact_type':'ConditionalPeakEfficiencyEnvelope',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/efficiency-envelope/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same six exposed UIUC bodies and106signed source rows;no new measurement,source acquisition or untouched holdout.',
                'Fixed printed J centers,printing hypotheses and authored regularity/error caps. No physical metrology,coordinate uncertainty,authenticated specimen or RPM/material intervention.',
                'Peak minimum/supremum concern admitted coefficient functions,not physical uncertainty. Eta or ideal-disk constraints are not imposed;above-one or unbounded ranges expose model insufficiency.',
                'Signed source rows and incompatible queries remain. No extrapolation beyond each union span or physical peak outside observed support.',
                'Accepted source parsing/written extension theory are shared or reused;independent cone/algebraic checks import no primary envelope/bisection. No formal proof checker.',
                'No native component map,aircraft,installed-system,physical validation,hardware,publication or operating authority. Source rights/metrology and fresh installation remain unresolved.']}
        assert not errors(obj),errors(obj);target=OUT/('efficiency-envelope-'+name+'.artifact.json')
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
