"""Actual cover/primal report forgeries and FND artifact refusal checks."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_service_optimum import record,STAGE,OUT,FREEZE
import optimum_audit as domain

OWNER=STAGE.parents[1]
def first(r):return next(v['optimization'] for row in r['queries'] for v in row['views'] if v['optimization'])
def point_dual(r):return next(v['optimization']['relaxation']['lower_dual'] for row in r['queries'] for v in row['views'] if v['optimization'] and v['optimization']['relaxation']['lower_dual'])
def anchor(r):return next(v['optimization']['new_anchor'] for row in r['queries'] for v in row['views'] if v['optimization'] and v['optimization']['new_anchor'])
def hole(r,c):c[0][4]=str((__import__('fractions').Fraction(c[0][3])+__import__('fractions').Fraction(c[0][4]))/2)

def negative(check):
    base=record.load(STAGE/'results/study.json');_,covers=record.read_covers(STAGE/'results/covers.json.gz');p=record.checked(FREEZE);domain.verify(base,covers,p,FREEZE,Counter())
    mutations=[('missing_query',lambda r,c:r['queries'].pop()),('missing_floor',lambda r,c:r['queries'][0]['views'].pop()),
        ('missing_cover_leaf',lambda r,c:c.pop()),('cover_gap',hole),('wrong_cover_query',lambda r,c:c[0].__setitem__(0,999)),
        ('zero_upper_ratio',lambda r,c:first(r)['relaxation'].update(upper='0')),
        ('false_local_dual',lambda r,c:point_dual(r).update(J='999')),
        ('false_new_thrust',lambda r,c:anchor(r).update(CT='999')),
        ('false_new_power',lambda r,c:anchor(r).update(minimum_p_upper='0')),
        ('false_whole_class_lower',lambda r,c:first(r)['enclosure'].update(lower='1')),
        ('false_remaining_gap',lambda r,c:first(r)['enclosure'].update(gap='0')),
        ('physical_promotion',lambda r,c:r['limits'].update(physical_validation=True))]
    checks=[]
    for name,mutate in mutations:
        fake,changed=deepcopy(base),deepcopy(covers);mutate(fake,changed)
        try:domain.verify(fake,changed,p,FREEZE,Counter())
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'service_optimum_certificate_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged report admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'positive_baseline_verified':True,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),'scope':'Actual closed/strict service-aware cover partitions,pointwise duals and complete anchored curves;not physical model validity or source authenticity.'}
    target=OUT/'service-optimum-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'service-optimum-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json','audit':STAGE/'results/audit.json','covers':STAGE/'results/covers.json.gz','analysis':OUT/'service-optimum-analysis.json'}
    units={k:'1' for k in ['advance_ratio','thrust_coefficient','power_coefficient','efficiency','coefficient_allowance','slope_cap','anchor_power_coefficient','useful_power_coefficient']}
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'dimensionless_anchored_curves_units'}]
        return found
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-03:service-optimum:1.0.0:'+name,'project_id':'AE-03','artifact_type':'ConditionalServiceEfficiencyOptimumEnclosure',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae03/service-optimum/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same432source queries,1728service views,six exposed UIUC sweeps and106signed rows. No new measurements,untouched holdout or calibrated service requirement.',
                'Retain all110capacity refusals and1268source-incompatible views. New work targets350admitted point-service views under unchanged authored classes.',
                'Continuous J upper covers distinguish permitted source-service equality from strict exclusions. Pointwise relaxation lower duals are not complete-function extension proofs.',
                'Every new whole-class lower bound uses an actual complete anchored curve or the unchanged parent complete witness. Retain numerical whole-class gaps;no exact global optimum or maximizing curve claim.',
                'Decompressed canonical cover bytes replay exactly;original gzip containers are separately hash-bound. Separate polynomial/geometry/Bernstein audit imports no new primary cover optimizer. Source/cone/gate/pi arithmetic and written theory remain shared,not a formal proof checker.',
                'All prior outcomes and failures remain. No physical efficiency or mission-service validation,native component map,material attribution,aircraft,hardware,publication or operating authority. Source rights/metrology and fresh installation remain unresolved.']}
        assert not errors(obj),errors(obj);target=OUT/('service-optimum-'+name+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['efficiency']='W'
            found=errors(fake);assert found;checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':18,'checks':checks,'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','FND_artifacts':6,'tamper_refusals':18})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.action](a.check)
