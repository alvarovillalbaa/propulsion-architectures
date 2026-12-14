"""Actual cover/primal report forgeries and FND artifact refusal checks."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_positive_service import record,STAGE,OUT,FREEZE
import service_audit as domain

OWNER=STAGE.parents[1]
def first(r):return next(v for row in r['queries'] for v in row['views'] if v['enclosure'])
def capacity(r):return next(row['capacity'] for row in r['queries'] if row['capacity'])
def dual(r):return next(v['witness']['lower_dual'] for row in r['queries'] for v in row['views'] if v['witness'] and v['witness']['lower_dual'])

def negative(check):
    base=record.load(STAGE/'results/study.json');p=record.checked(FREEZE);domain.verify(base,p,FREEZE,Counter())
    mutations=[('missing_query',lambda r:r['queries'].pop()),('missing_floor',lambda r:r['queries'][0]['views'].pop()),
        ('false_capacity',lambda r:capacity(r).update(maximum_service='0')),
        ('false_capacity_anchor',lambda r:capacity(r).update(J='999')),
        ('zero_service_floor',lambda r:first(r).update(sigma='0')),
        ('zero_power_witness',lambda r:first(r)['witness'].update(minimum_p_upper='0')),
        ('false_lower_dual',lambda r:dual(r).update(J='999')),
        ('false_efficiency_lower',lambda r:first(r)['enclosure'].update(lower='1')),
        ('unit_efficiency_upper',lambda r:first(r)['enclosure'].update(upper='1')),
        ('false_count',lambda r:r['counts'].update(compatible_source_classes=0)),
        ('global_optimum_promotion',lambda r:first(r)['enclosure'].update(global_optimum_claimed=True)),
        ('physical_promotion',lambda r:r['limits'].update(physical_validation=True))]
    checks=[]
    for name,mutate in mutations:
        fake=deepcopy(base);mutate(fake)
        try:domain.verify(fake,p,FREEZE,Counter())
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'positive_service_certificate_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged report admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'positive_baseline_verified':True,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),'scope':'Actual service capacity duals,whole-curve lower witnesses and strict caps;not physical model validity or source authenticity.'}
    target=OUT/'positive-service-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'positive-service-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json','audit':STAGE/'results/audit.json','analysis':OUT/'positive-service-analysis.json'}
    units={k:'1' for k in ['advance_ratio','thrust_coefficient','power_coefficient','efficiency','coefficient_allowance','slope_cap','anchor_power_coefficient','useful_power_coefficient']}
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'dimensionless_anchored_curves_units'}]
        return found
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:positive-service:1.0.0:'+name,'project_id':'AE-03','artifact_type':'ConditionalPositiveServiceEnclosure',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/positive-service/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same432source queries,six exposed UIUC sweeps and106signed rows. Four authored dimensionless service floors create1728views,not new empirical samples or physical mission requirements.',
                'Service q=J*CT is required at the evaluation point only. Exact continuous class capacity uses quadratic upper duals and complete attaining curves;it is not measured equipment capability.',
                'Full-curve lower efficiency witnesses meet the service floor and globally strict-positive CP. Global efficiency optima remain unresolved;do not treat the analytic cap interval as an optimum enclosure on its own.',
                'The strictly subunit universal cap applies over positive observed J support under ideal axial-disk power. It includes no practical loss,uncertainty,geometry/material intervention or extrapolation model.',
                'Independent geometry,Bernstein gate and root-inequality readbacks import no new primary constructor/optimizer. Accepted source/cone/pi arithmetic and written theory remain shared;not a formal proof checker.',
                'All prior outcomes and failures remain. No physical validation,native component map,aircraft,installed-system,hardware,publication or operating authority. Source rights/metrology and fresh installation remain unresolved.']}
        assert not errors(obj),errors(obj);target=OUT/('positive-service-'+name+'.artifact.json')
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
