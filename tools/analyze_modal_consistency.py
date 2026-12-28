"""Complete finite-readout tables; first-phase hashes remain external bindings."""
import argparse
import ast
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/modal-consistency-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import record
FREEZE='e9d6322187c8f89899923390ca82a9f9f06035324ea9ebce63db0bec15756771'


def pins():
    first=record.load(OUT/'modal-consistency-first-phases.json');assert first['status']=='PASS' and len(first['checks'])==2
    rows=[ast.literal_eval(c['stdout'].splitlines()[-1]) for c in first['checks']]
    assert all(c['returncode']==0 for c in first['checks']) and all(r['status']=='PASS' and r['mode']=='capture' for r in rows)
    return [r['sha256'] for r in rows]


def csv_bytes(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()


def analyze():
    record.checked(FREEZE);study,audit=pins();assert record.sha(STAGE/'results/study.json')==study and record.sha(STAGE/'results/audit.json')==audit
    s=record.load(STAGE/'results/study.json');cases=[];vertices=[];boxes=[];boundaries=[];strata=[]
    for r in s['source_cases']:
        cases.append({'case_id':r['case_id'],'kappa':r['kappa'],'mu':r['mu'],'S_lower':r['S0_interval'][0],'S_upper':r['S0_interval'][1],
            'T_lower':r['T0_interval'][0],'T_upper':r['T0_interval'][1],'parent_row_sha256':r['parent_row_sha256']})
    for r in s['vertices']:
        scale=r['exact_scale_parameters'];vertices.append({'vertex_id':r['vertex_id'],'case_id':r['case_id'],'card_id':r['card_id'],'signs':','.join(map(str,r['signs'])),
            'compliance_factor':r['readout_factors'][0],'omega1_squared_factor':r['readout_factors'][1],'omega2_squared_factor':r['readout_factors'][2],
            'S_lower':r['S_interval'][0],'S_upper':r['S_interval'][1],'T_lower':r['T_interval'][0],'T_upper':r['T_interval'][1],
            'status':r['status'],'boundary_id':r['boundary_id'] or '',
            'rigidity_over_source':'' if scale is None else scale['rigidity_over_source'],'root_stiffness_over_source':'' if scale is None else scale['root_stiffness_over_source']})
    for r in s['boxes']:
        outer=r['outer_rectangle_decision'];boxes.append({'box_id':r['box_id'],'case_id':r['case_id'],'card_id':r['card_id'],'factor':r['factor'],'status':r['status'],
            'incompatible_corners':len(r['incompatible_corner_ids']),'unresolved_corners':len(r['unresolved_corner_ids']),
            'outer_rectangle_status':'' if outer is None else outer['status'],'contains_physical_source_center':r['contains_physical_source_center']})
    for key,r in sorted(s['boundaries'].items()):
        boundaries.append({'boundary_id':key,'S_lower':r['S_interval'][0],'S_upper':r['S_interval'][1],'crosses_S_one':r['crosses_S_one'],
            'massless_beta1_lower':r['massless_first_beta_interval'][0],'massless_beta1_upper':r['massless_first_beta_interval'][1],
            'massless_kappa_lower':r['massless_kappa_interval'][0],'massless_kappa_upper':r['massless_kappa_interval'][1],
            'massless_beta2_lower':r['massless_second_beta_interval'][0],'massless_beta2_upper':r['massless_second_beta_interval'][1],
            'T_boundary_lower':r['massless_T_interval'][0],'T_boundary_upper':r['massless_T_interval'][1] or '', 'bisections':r['bisections']})
    for card in record.load(STAGE/'inputs.json')['finite_readout_cards']:
        for k in sorted({r['kappa'] for r in s['source_cases']},key=Q):
            ids={r['case_id'] for r in s['source_cases'] if r['kappa']==k};vs=[v for v in s['vertices'] if v['case_id'] in ids and v['card_id']==card['id']];bs=[b for b in s['boxes'] if b['case_id'] in ids and b['card_id']==card['id']]
            strata.append({'card_id':card['id'],'source_kappa':k,'cases':len(ids),'vertices':len(vs),'exact_scale_controls':sum(v['status']=='EXACT_SOURCE_SCALE_CONTROL' for v in vs),
                'other_physical_vertices':sum(v['status']=='PHYSICAL_UNIQUE' for v in vs),'incompatible_vertices':sum(v['status'].startswith('NO_') for v in vs),
                'unresolved_vertices':sum(v['status'].startswith('UNRESOLVED') for v in vs),'all_box_readings_certified':sum(b['status']=='ALL_READOUTS_PHYSICAL_CERTIFIED' for b in bs),
                'boxes_with_incompatible_corner':sum(b['status']=='HAS_INCOMPATIBLE_CORNER' for b in bs),'other_box_statuses':sum(b['status'] not in ['ALL_READOUTS_PHYSICAL_CERTIFIED','HAS_INCOMPATIBLE_CORNER'] for b in bs)})
    tables={'modal-consistency-cases.csv':cases,'modal-consistency-vertices.csv':vertices,'modal-consistency-boxes.csv':boxes,'modal-consistency-boundaries.csv':boundaries}
    payloads={n:csv_bytes(v) for n,v in tables.items()}
    result={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':study,'audit':audit},'counts':s['counts'],'support_card_strata':strata,
        'finite_boxes_equal_prior_differential_boxes':False,'all_boxes_contain_physical_source_centers':True,'incompatible_corner_means_empty_inverse_set':False,
        'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'new_measurements':0,'material_parameters_identified':False,'physical_validation':False,'complete_parameter_noise_inverse_enclosed':False,'physical_error_coverage_verified':False,'rotor_qualification':False,'operating_authority':'none'}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();obj,tables,payloads=analyze();payloads['modal-consistency-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:assert (OUT/n).read_bytes()==b,n
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    print({'status':'PASS','CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(len(r) for rows in tables.values() for r in rows),'CSV_bytes':sum(len(b) for n,b in payloads.items() if n.endswith('.csv'))})
