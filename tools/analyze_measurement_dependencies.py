"""Lossless source and signed-sensitivity exports without physical error bars."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/measurement-dependencies-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));import record
FREEZE='0cd778bccabeb86a9d777d400a28a52371dc563e754dfb7a012fe5f86898847b'
STUDY='9b4d7228ed7595e63cbd9c97ebfdb336e314db97b627b0d4529ccc4e64ee6aa7'
AUDIT='0d490cc5348c1c5be7347c2c13b8e915cb144b64e60ec36a0d9b770d8259c12b'


def outward(interval):
    lo,hi=map(F,interval);s=10**10
    def show(n):return str(n//s)+'.'+str(n%s).zfill(10)
    return [show((lo*s).__floor__()),show((hi*s).__ceil__())]


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    d=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json')
    assert a['status']=='PASS' and a['counts']==d['counts'] and a['study_sha256']==STUDY
    source=[{'curve_id':r['curve_id'],'kind':r['kind'],'row_index':r['row_index'],'field':k,'source_lexeme':v} for r in d['source_rows'] for k,v in r['lexemes'].items()]
    roles=[]
    for r in d['roles']:
        roles.append({**{k:r[k] for k in ['curve_id','row_index','card_id','domain']},
            **{v+'_'+side:r['bounds'][v][i] for v in ['J','CT','CP','eta'] for i,side in enumerate(['lo','hi'])},
            'relaxed_eta_lo':r['independent_coefficient_eta_relaxation'][0],'relaxed_eta_hi':r['independent_coefficient_eta_relaxation'][1],
            'extra_eta_width':r['extra_eta_width'],'physical_uncertainty_admission':r['physical_uncertainty_admission']})
    cards=[{'card_id':r['id'],'shared_eta_factor_lo':r['ratio_bounds']['eta'][0],'shared_eta_factor_hi':r['ratio_bounds']['eta'][1],
        'relaxed_eta_factor_lo':r['independent_coefficient_eta_relaxation'][0],'relaxed_eta_factor_hi':r['independent_coefficient_eta_relaxation'][1],
        'extra_normalized_width':r['extra_normalized_width']} for r in d['factor_cards']]
    proxy=[{'varied_proxy_input':r['varied_proxy_input'],'relative_halfwidth':r['relative_halfwidth'],
        'eta0_factor_lo':r['eta0_factor_bounds'][0],'eta0_factor_hi':r['eta0_factor_bounds'][1],'actual_corrected_source_eta':r['actual_corrected_source_eta']} for r in d['pitot_proxy']]
    tables={'measurement-dependencies-source.csv':source,'measurement-dependencies-roles.csv':roles,
        'measurement-dependencies-factors.csv':cards,'measurement-dependencies-proxy.csv':proxy,'measurement-dependencies-links.csv':d['source_index_links']}
    raw={}
    for name,rows in tables.items():
        f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);raw[name]=f.getvalue().encode()
    result={'status':'PASS','version':record.VERSION,'scientific_pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':d['counts'],
        'factor_displays':{c['id']:{'shared_eta_factor_outward':outward(c['ratio_bounds']['eta']),
            'independent_coefficient_eta_relaxation_outward':outward(c['independent_coefficient_eta_relaxation'])} for c in d['factor_cards']},
        'CSV_rows':{k:len(v) for k,v in tables.items()},'CSV_cells':{k:sum(len(r) for r in v) for k,v in tables.items()},
        'CSV_sha256':{k:hashlib.sha256(v).hexdigest() for k,v in raw.items()},'source_body_bytes':4491786,
        'source_PDF_pages':{'methods2011':18,'fixture2015':4},'selected_pages_visually_reviewed':4,
        'physical_validation':False,'physical_uncertainty_admitted':False,'limits':d['limits']}
    return result,raw


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args();result,raw=analyze()
    for name,data in raw.items():
        if args.check:assert (OUT/name).read_bytes()==data
        else:
            with (OUT/name).open('xb') as f:f.write(data)
    path=OUT/'measurement-dependencies-analysis.json'
    if args.check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','CSV_rows':result['CSV_rows'],'factor_displays':result['factor_displays']})
