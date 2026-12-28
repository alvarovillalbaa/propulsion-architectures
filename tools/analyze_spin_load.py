"""Display reused continuum orders without claiming new spinning solutions."""
import argparse
import csv
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1]
STAGE=OWNER/'successors/spin-load-order-v1'
OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE))
import record

FREEZE='db9ed1c61685d7022c23266e1d790a5f8918359d1f6f1d659f39ece506fa5169'


def csv_bytes(rows):
    buffer=io.StringIO(newline='')
    writer=csv.DictWriter(buffer,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    return buffer.getvalue().encode()


def analyze():
    record.checked(FREEZE)
    r=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json')
    if a['status']!='PASS' or a['study_sha256']!=record.sha(STAGE/'results/study.json'):
        raise ValueError('unaccepted audit')
    orders=[]
    units={'deflection_m':'m','slope_rad':'rad','root_bending_moment_N_m':'N*m'}
    for x in r['source_interval_comparisons']:
        orders.append({'shape':x['shape'],'slow_rpm':x['slow_rpm'],'fast_rpm':x['fast_rpm'],
            'quantity':x['quantity'],'unit':units[x['quantity']],'node_index':x['node_index'],'radius_m':x['radius_m'],
            'slow_lower':x['slow_interval'][0],'slow_upper':x['slow_interval'][1],
            'fast_lower':x['fast_interval'][0],'fast_upper':x['fast_interval'][1],
            'gap_lower_exact':x['slow_minus_fast'][0],'gap_upper_exact':x['slow_minus_fast'][1],'status':x['status']})
    cells=[]
    for h in r['prestress_hypotheses']:
        for j,c in enumerate(h['cells']):
            cells.append({'case':h['case'],'source_domain':h['inherited_domain_status'],'section_index':j,
                'a_m':c['a_m'],'b_m':c['b_m'],'EI_N_m2':c['EI_N_m2'],'mass_per_length_kg_m':c['mass_per_length_kg_m'],
                'N_over_Omega2_constant':c['N_over_Omega2_local_coefficients'][0],
                'N_over_Omega2_linear':c['N_over_Omega2_local_coefficients'][1],
                'N_over_Omega2_quadratic':c['N_over_Omega2_local_coefficients'][2]})
    tables={'spin-load-orders.csv':orders,'spin-load-prestress.csv':cells,
        'spin-load-transport.csv':r['source_load_class_transport']}
    payloads={n:csv_bytes(v) for n,v in tables.items()}
    analysis={'status':'PASS','freeze_sha256':FREEZE,'study_sha256':record.sha(STAGE/'results/study.json'),
        'audit_sha256':record.sha(STAGE/'results/audit.json'),'counts':r['counts'],
        'counterexample_split_minus_central':r['increasing_tension_counterexample']['split_minus_central'],
        'CSV_rows':{n:len(v) for n,v in tables.items()},'new_continuum_solves':0,
        'new_spinning_optimum_values_evaluated':False,'physical_validation':False,
        'continuous_order_justification':'written_negative_part_and_convex_influence_proof;not_node_sampling'}
    return analysis,tables,payloads


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    analysis,tables,payloads=analyze()
    outputs={OUT/'spin-load-analysis.json':record.encoded(analysis),**{OUT/n:v for n,v in payloads.items()}}
    for path,raw in outputs.items():
        if args.check:
            assert path.read_bytes()==raw,path
        else:
            with path.open('xb') as stream:stream.write(raw)
    rows=cells=0
    for name,wanted in tables.items():
        actual=list(csv.DictReader(io.StringIO((OUT/name).read_text(),newline='')))
        assert len(actual)==len(wanted)
        for a,b in zip(actual,wanted,strict=True):
            assert a=={k:str(v) for k,v in b.items()}
            cells+=len(a)
        rows+=len(actual)
    print({'status':'PASS','CSV_rows':rows,'CSV_cells':cells})


if __name__=='__main__':main()
