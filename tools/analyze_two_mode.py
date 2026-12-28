"""Complete inverse-sensitivity tables and outward-only presentation."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/two-mode-inference-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import record
FREEZE='6e4e1aab10dd251a42c4031f88bd2026729bdb45b2d93daea11d73efbc41a388'
STUDY='20c38dcbc578e0267fc20fc4ca9f098c42e0fc5d53aca4c2f3545478e232132c'
AUDIT='72df8516a841412e7a80b62d54e0419332ae9f2b158bbf180ee6d1f4583ccc0b'


def display(pair,places=6):
    lo,hi=map(Q,pair);s=10**places;a=lo.numerator*s//lo.denominator;b=-((-hi.numerator*s)//hi.denominator)
    def fmt(n):return ('-' if n<0 else '')+str(abs(n)//s)+'.'+str(abs(n)%s).zfill(places)
    return [fmt(a),fmt(b)]


def csv_bytes(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()


def analyze():
    record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    s=record.load(STAGE/'results/study.json');cases=[];matrices=[];boxes=[];vertices=[];supports=[]
    for r in s['cases']:
        core=r['core'];cases.append({'case_id':r['case_id'],'kappa':r['kappa'],'mu':r['mu'],'determinant_lower':core['determinant'][0],'determinant_upper':core['determinant'][1],
            'identity_max_interval_width':core['identity_max_interval_width'],'mu_prime_lower':core['mu_prime_fixed_pair'][0],'mu_prime_upper':core['mu_prime_fixed_pair'][1],
            'second_frequency_prime_lower':core['second_log_frequency_prime_fixed_pair'][0],'second_frequency_prime_upper':core['second_log_frequency_prime_fixed_pair'][1]})
        for kind in ['jacobian','inverse_jacobian']:
            for i,row in enumerate(core[kind]):
                for j,bounds in enumerate(row):matrices.append({'case_id':r['case_id'],'kappa':r['kappa'],'mu':r['mu'],'matrix':kind,'row':i,'column':j,'lower':bounds[0],'upper':bounds[1]})
        for b in r['noise_boxes']:
            box={'case_id':r['case_id'],'kappa':r['kappa'],'mu':r['mu'],'card_id':b['card_id'],'step_size_diagnostic':b['step_size_diagnostic'],
                'scaled_step_lower':b['maximum_scaled_step_radius'][0],'scaled_step_upper':b['maximum_scaled_step_radius'][1]}
            for field,values in zip(['ln_D','ln_K','mu_additive'],b['parameter_radius_bounds'],strict=True):
                box[field+'_lower'],box[field+'_upper']=values;box[field+'_lower_out6'],box[field+'_upper_out6']=display(values)
            boxes.append(box)
            for i,v in enumerate(b['vertices']):
                flat={'case_id':r['case_id'],'kappa':r['kappa'],'mu':r['mu'],'card_id':b['card_id'],'vertex':i,'signs':';'.join(map(str,v['signs'])),'root_inertia_step_status':v['root_inertia_step_status']}
                for j,pair in enumerate(v['parameter_delta']):flat[f'delta{j}_lower'],flat[f'delta{j}_upper']=pair
                vertices.append(flat)
    for k in record.load(STAGE/'inputs.json')['support_ratios']:
        selected=[b for b in boxes if b['kappa']==k and b['card_id']=='log-radius-1e-6']
        row={'kappa':k,'cases':len(selected),'within_radius':sum(b['step_size_diagnostic']=='WITHIN_AUTHORED_RADIUS' for b in selected)}
        for field in ['ln_D','ln_K','mu_additive']:
            values=[max(Q(b[field+'_lower']) for b in selected),max(Q(b[field+'_upper']) for b in selected)]
            row[field+'_maximum_lower_exact'],row[field+'_maximum_upper_exact']=map(str,values)
            row[field+'_maximum_lower_out6'],row[field+'_maximum_upper_out6']=display(values)
        supports.append(row)
    tables={'two-mode-cases.csv':cases,'two-mode-matrices.csv':matrices,'two-mode-boxes.csv':boxes,'two-mode-vertices.csv':vertices};payloads={n:csv_bytes(v) for n,v in tables.items()}
    result={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':s['counts'],'support_display_1e6':supports,
        'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'new_measurements':0,'material_parameters_identified':False,'physical_validation':False,'nonlinear_noise_inverse_enclosed':False,'operating_authority':'none'}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();obj,tables,payloads=analyze();payloads['two-mode-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:assert (OUT/n).read_bytes()==b,n
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    print({'status':'PASS','CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(len(r) for rows in tables.values() for r in rows)})
