"""Full box comparison, critical constants and authored point enclosures."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/modal-box-interior-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import records
FREEZE='16eec3fe011480c8aec4e52f240beaf861277929a930e6a3dda5d15234528879'
STUDY='0764438c7d9bece486b438a929699c4e5d805d50d20eb9086d259f9fe287e4e6'
AUDIT='6ebabacd9cbfae3c89c385395df06a0954420a7cadb98505e8a149287285494a'


def display(pair,places=12):
    lo,hi=map(Q,pair);scale=10**places;a=lo.numerator*scale//lo.denominator;b=-((-hi.numerator*scale)//hi.denominator)
    def fmt(n):return ('-' if n<0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(places)
    return [fmt(a),fmt(b)]


def csv_bytes(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()


def analyze():
    records.checked(FREEZE);assert records.sha(STAGE/'results/study.json')==STUDY and records.sha(STAGE/'results/audit.json')==AUDIT
    s=records.load(STAGE/'results/study.json');boxes=[];critical=[];strata=[];points=[]
    for r in s['boxes']:
        row={k:r[k] for k in ['box_id','case_id','card_id','source_kappa','source_mu','factor','parent_status','status','proof']}
        for k in ['source_ratio_interval','ratio_at_q2_max_max_interval','worst_T_interval','first_signature_max_interval','second_signature_min_interval','critical_first_frequency_squared_factor_interval']:
            row[k+'_lower'],row[k+'_upper']=r[k]
        row.update(incompatible_corners=len(r['incompatible_corner_ids']),contains_physical_source_center=r['contains_physical_source_center']);boxes.append(row)
    for k in ['beta1_interval','beta2_interval','kappa_interval','lambda1_interval','lambda2_interval','S_interval','T_interval','ratio_interval']:
        lo,hi=s['critical'][k];a,b=display([lo,hi]);critical.append({'quantity':k,'lower_exact':lo,'upper_exact':hi,'lower_out12':a,'upper_out12':b,'units':'1','definitions_are_correlated':True})
    c=s['corners_only_counterexample'];T=c['normalized_c']
    specs=[('left_endpoint',c['endpoints'][0]['normalized_q1_interval'],'PHYSICAL_UNIQUE','1'),('critical_interior',c['critical_normalized_q1_interval'],'NO_NONNEGATIVE_ROOT_INERTIA',''),('right_endpoint',c['endpoints'][1]['normalized_q1_interval'],'PHYSICAL_UNIQUE','10')]
    for name,p,status,k in specs:
        a,b=display(p);points.append({'point':name,'q1_lower_exact':p[0],'q1_upper_exact':p[1],'q1_lower_out12':a,'q1_upper_out12':b,
            'normalized_c_exact':T,'normalized_q2_exact':'1','status':status,'endpoint_source_kappa':k,'independent_physical_observation':False})
    for card in ['reciprocal-1e-4','reciprocal-1e-6']:
        for k in sorted({r['source_kappa'] for r in s['boxes']},key=Q):
            rs=[r for r in s['boxes'] if r['source_kappa']==k and r['card_id']==card]
            strata.append({'card_id':card,'source_kappa':k,'boxes':len(rs),'parent_all_certified':sum(r['parent_status']=='ALL_READOUTS_PHYSICAL_CERTIFIED' for r in rs),
                'parent_open':sum(r['parent_status']=='INTERIOR_NOT_CERTIFIED' for r in rs),'new_all_certified':sum(r['status']=='ALL_READOUTS_PHYSICAL_CERTIFIED' for r in rs),
                'mixed_corner':sum(r['status']=='HAS_INCOMPATIBLE_CORNER' for r in rs),'other_statuses':sum(r['status'] not in ['ALL_READOUTS_PHYSICAL_CERTIFIED','HAS_INCOMPATIBLE_CORNER'] for r in rs),
                'incompatible_corner_ids':sum(len(r['incompatible_corner_ids']) for r in rs)})
    tables={'modal-box-interior-boxes.csv':boxes,'modal-box-interior-critical.csv':critical,'modal-box-interior-counterexample.csv':points,'modal-box-interior-strata.csv':strata}
    payloads={n:csv_bytes(v) for n,v in tables.items()}
    result={'version':records.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':s['counts'],'critical_outward':critical,
        'resolved_prior_open_rows':[r for r in boxes if r['parent_status']=='INTERIOR_NOT_CERTIFIED'],'strata':strata,'counterexample_points':points,'counterexample_c_out12':display([T,T]),
        'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'all_source_boxes_contain_physical_centers':True,'legacy_parent_auditor_shared':True,'counterexample_points_are_numerical_enclosures_not_error_boxes':True,
        'new_measurements':0,'material_parameters_identified':False,'physical_validation':False,'complete_parameter_noise_inverse_enclosed':False,'physical_error_coverage_verified':False,'rotor_qualification':False,'operating_authority':'none'}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();obj,tables,payloads=analyze();payloads['modal-box-interior-analysis.json']=records.encoded(obj)
    for n,b in payloads.items():
        if a.check:assert (OUT/n).read_bytes()==b,n
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    print({'status':'PASS','CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(len(r) for rows in tables.values() for r in rows),'CSV_bytes':sum(len(b) for n,b in payloads.items() if n.endswith('.csv'))})
