"""Exact-rational readback and export of the fixed delivered-coolant v1 result."""

import argparse
import collections
import csv
import hashlib
import io
import json
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT/'successors/delivered-coolant-v1'
OUT = ROOT/'docs/results/2026/11-18'
FREEZE = '3241229c33da7e93d28d06c7c395f297f83a7a11f8e71632b2879cddc515e890'
STUDY = '7f3b29548cc4e46b77362252ecbede4f3127e9fa86840735e8810127ec691965'


def load(path): return json.loads(path.read_bytes())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def box(value):
    lo, hi = map(F, value)
    if lo > hi: raise ValueError('unordered bound')
    return lo, hi
def sub(a, b): return a[0]-b[1], a[1]-b[0]
def add(a, b): return a[0]+b[0], a[1]+b[1]
def scale(a, x): return a[0]*x, a[1]*x
def zero(a):
    if not a[0] <= 0 <= a[1]: raise ValueError('exact rational identity excludes zero')


def analyze(study, designs, parent):
    expected = {(p, f, a) for p in ('native_light','falling_30s','rising_30s','reversal_60s','steps_45s','constant_300s')
                for f in (.4,.6,1.) for a in ('source_ambient','hot_320K')}
    keys = [(r['profile_id'],r['fc_fraction'],r['ambient_condition']) for r in study['rows']]
    if len(keys)!=36 or set(keys)!=expected or study['condition_count']!=36 or study['status']!='PASS': raise ValueError('incomplete matrix')
    design_map = {(r['profile_id'],r['fc_fraction']):r for r in designs['designs']}
    predicates = cells = 0
    for r in study['rows']:
        design = design_map[(r['profile_id'],r['fc_fraction'])]
        if r['status']!='PASS' or [v['factor'] for v in r['levels']] != [1,4,16,64]: raise ValueError('failed/omitted level')
        quantities = set(r['bounds'])
        for key in quantities:
            lo = max(F(v['bounds'][key][0]) for v in r['levels']); hi = min(F(v['bounds'][key][1]) for v in r['levels'])
            if box(r['bounds'][key])!=(lo,hi): raise ValueError('intersection differs')
            predicates += 1
        for v in [r,*r['levels']]:
            if set(v['bounds'])!=quantities: raise ValueError('quantity omitted')
            b = {k:box(z) for k,z in v['bounds'].items()}
            if any(z[0]<0 for k,z in b.items() if k not in ('rejected_heat_J','thermal_change_J','thermal_ledger_residual_J','system_ledger_residual_J')): raise ValueError('negative nonnegative quantity')
            zero(sub(b['requested_shaft_J'],add(b['delivered_shaft_J'],b['unmet_shaft_J'])))
            for use, rem, cap in (('carrier_withdrawn_J','remaining_carrier_J','carrier_available_J'),('buffer_withdrawn_J','remaining_buffer_J','buffer_available_J')):
                available=F(design[cap])
                if b[use][1]>available or b[rem][1]>available: raise ValueError('resource overspend')
                zero(sub(add(b[use],b[rem]),(available,available)))
            zero(sub(add(b['converter_input_J'],b['storage_lost_J']),b['carrier_withdrawn_J']))
            zero(sub(add(b['converter_input_J'],b['buffer_withdrawn_J']),add(b['delivered_shaft_J'],b['heat_J'])))
            zero(sub(sub(b['coolant_input_J'],b['rejected_heat_J']),b['thermal_change_J']))
            zero(b['thermal_ledger_residual_J']); zero(b['system_ledger_residual_J'])
            predicates += 12
        for v in r['levels']:
            for regimes in v['regimes'].values():
                if sum(regimes.values())!=v['cells']: raise ValueError('depletion cell coverage differs')
                predicates+=1
            if r['ambient_condition']=='source_ambient': cells+=v['cells']
        b={k:box(z) for k,z in r['bounds'].items()}
        service='PASS' if b['unmet_shaft_J'][1]==0 else 'FAIL' if b['unmet_shaft_J'][0]>0 else 'INDETERMINATE'
        temperature='PASS' if b['maximum_temperature_K'][1]<=355 else 'FAIL' if b['maximum_temperature_K'][0]>355 else 'INDETERMINATE'
        combined='FAIL' if 'FAIL' in (service,temperature) else 'PASS' if service==temperature=='PASS' else 'INDETERMINATE'
        if (service,temperature,combined)!=(r['requested_service_screen'],r['temperature_screen'],r['service_and_temperature_screen']): raise ValueError('service/thermal screen differs')
        if r['temperature_width_diagnostic']!=('RESOLVED' if b['maximum_temperature_K'][1]-b['maximum_temperature_K'][0]<=F(1,20) else 'UNRESOLVED'): raise ValueError('temperature width differs')
        if r['unmet_width_diagnostic']!=('RESOLVED' if (b['unmet_shaft_J'][1]-b['unmet_shaft_J'][0])/b['requested_shaft_J'][0]<=F(1,100) else 'UNRESOLVED'): raise ValueError('service width differs')
        predicates+=5
    bykey=dict(zip(keys,study['rows']))
    for p,f,a in expected:
        if a!='source_ambient': continue
        x,z=bykey[(p,f,a)],bykey[(p,f,'hot_320K')]
        for key in ('requested_shaft_J','delivered_shaft_J','unmet_shaft_J','carrier_withdrawn_J','converter_input_J','storage_lost_J','buffer_withdrawn_J','heat_J','remaining_carrier_J','remaining_buffer_J'):
            if box(x['bounds'][key])!=box(z['bounds'][key]): raise ValueError('ambient affected prescribed power model')
            predicates+=1
    counts={k:dict(sorted(collections.Counter(r[k] for r in study['rows']).items())) for k in ('requested_service_screen','temperature_screen','service_and_temperature_screen','temperature_width_diagnostic','unmet_width_diagnostic')}
    failing=[{'profile_id':r['profile_id'],'fc_fraction':r['fc_fraction'],'ambient_condition':r['ambient_condition'],'maximum_temperature_K':r['bounds']['maximum_temperature_K']} for r in study['rows'] if r['temperature_screen']=='FAIL']
    comparisons=[]
    old={(r['profile_id'],r['fc_fraction'],r['ambient_condition']):r for r in parent['rows']}
    for key,r in zip(keys,study['rows']):
        d=sub(box(r['bounds']['maximum_temperature_K']),box(old[key]['bounds']['maximum_temperature_K']))
        comparisons.append({'profile_id':key[0],'fc_fraction':key[1],'ambient_condition':key[2],
                            'display_temperature_difference_K':[float(x) for x in d],
                            'relation':'provably_lower' if d[1]<0 else 'provably_higher' if d[0]>0 else 'overlap'})
    return {'status':'PASS','condition_count':36,'source_case_count':18,'source_case_level_cells':cells,
            'thermal_updates':2*cells,'exact_rational_readback_predicates':predicates,'counts':counts,'thermal_failures':failing,
            'comparison_to_required_demand':comparisons,'physical_validation':False,'new_holdout':False,
            'interpretation':'Finite exposed T2 scenarios; service/temperature only; unknown full aircraft validity.'}


def csv_bytes(study):
    quantity_names=list(study['rows'][0]['bounds'])
    fields=['profile_id','fc_fraction','ambient_condition','requested_service_screen','temperature_screen','service_and_temperature_screen']
    fields += [key+'_'+side for key in quantity_names for side in ('lo','hi')]
    stream=io.StringIO(newline=''); writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');writer.writeheader()
    for r in study['rows']:
        row={key:r[key] for key in fields[:6]}
        row.update({key+'_'+side:r['bounds'][key][j] for key in quantity_names for j,side in enumerate(('lo','hi'))})
        writer.writerow(row)
    data=stream.getvalue().encode()
    read=list(csv.DictReader(io.StringIO(data.decode())))
    if len(read)!=36: raise ValueError('CSV row omitted')
    for r,z in zip(study['rows'],read):
        for key in quantity_names:
            if box([z[key+'_lo'],z[key+'_hi']])!=box(r['bounds'][key]): raise ValueError('CSV bound differs')
    return data,36*len(quantity_names)*2


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if sha(STAGE/'freeze.json')!=FREEZE or sha(STAGE/'results/study.json')!=STUDY: raise ValueError('external source/outcome binding differs')
    study=load(STAGE/'results/study.json')
    result=analyze(study,load(STAGE/'inputs.json'),load(ROOT/'successors/continuous-coolant-v1/results/study.json'))
    csv_data,n=csv_bytes(study);result['CSV_scalar_endpoint_readbacks']=n
    summary=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    for path,data in ((OUT/'delivered-coolant-analysis-v1.0.1.json',summary),(OUT/'delivered-coolant.csv',csv_data)):
        if args.check:
            if path.read_bytes()!=data: raise ValueError('analysis export differs:'+str(path))
        elif path.exists():
            if path.read_bytes()!=data: raise ValueError('existing analysis export differs:'+str(path))
        else:
            with path.open('xb') as stream:stream.write(data)
    print(json.dumps({k:v for k,v in result.items() if k not in ('comparison_to_required_demand','thermal_failures')}))


if __name__=='__main__':main()
