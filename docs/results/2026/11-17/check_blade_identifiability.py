"""Preserving dual-runtime replay and adversarial inverse-study verification."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OWNER=Path(__file__).resolve().parents[4]
EVIDENCE=Path(__file__).resolve().parent
STAGE=OWNER/'successors/blade-identifiability-v1'
FREEZE='63901245058587b761b731d83698406051169a2917a94b5e80d4d21fadd40ecc'
STUDY='b96183bc8a5b22cde9800209a057af765ff5ba77508f80fb76fbaca429cd0470'
AUDIT='c671bf1eb195e90cec5b8f514587ecbf30829799f85ec386555e2cb68505a49d'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def snapshot():
    return {str(p.relative_to(STAGE)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)}
            for p in sorted(STAGE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}


def write(name,obj):
    with (EVIDENCE/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['replay','forgeries']);a=p.parse_args()
    assert sha(STAGE/'freeze.json')==FREEZE and sha(STAGE/'results/study.json')==STUDY and sha(STAGE/'results/independent.json')==AUDIT
    before=snapshot()
    if a.action=='replay':
        rows=[]
        for runtime,exe in [('3.12',sys.executable),('3.11','/opt/homebrew/bin/python3.11')]:
            for action in ['replay','audit-replay']:
                cmd=[exe,'-B',str(STAGE/'study.py'),action,'--freeze-sha256',FREEZE,'--study-sha256',STUDY]
                if action=='audit-replay':cmd+=['--audit-sha256',AUDIT]
                result=subprocess.run(cmd,cwd=OWNER,capture_output=True,text=True)
                rows.append({'runtime':runtime,'action':action,'exit_code':result.returncode,'stdout':result.stdout.strip(),'stderr':result.stderr.strip()})
                assert result.returncode==0,rows[-1]
        assert snapshot()==before
        write('blade-identifiability-replay.json',{'status':'PASS','checks':rows,'stage_files_preserved_hash_bytes_string_ns':before,
              'new_dependencies_or_environments':0,'source_export_or_fresh_install':False})
        print('PASS4 exact replays;15 frozen source/first-output files preserved')
    else:
        sys.path.insert(0,str(STAGE));import study;import audit;import reference
        card,protocol,parent,parent_audit=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes())
        def cached(fn):
            memo={}
            def wrapper(*args):
                key=repr(args)
                if key not in memo:memo[key]=fn(*args)
                return memo[key]
            return wrapper
        reference.spectrum=cached(reference.spectrum)
        baseline=audit.check(report,card,protocol,parent,parent_audit);assert baseline['status']=='PASS',baseline['errors']
        variants=[]
        bad=deepcopy(report);bad['FE_sensitivities'][0]['log_sigma_sensitivity']='0.01';variants.append(('sensitivity_changed',bad))
        bad=deepcopy(report);bad['FE_sensitivities'][0]['weighted_shear_form']='0';variants.append(('energy_fraction_changed',bad))
        bad=deepcopy(report);bad['FE_inverse_pairs'][0]['inverse']['structural_null_vectors_exact'][0][0]='2';variants.append(('null_direction_forged',bad))
        bad=deepcopy(report);bad['FE_inverse_pairs'][0]['inverse']['authored_error_boxes'][0]['group_log_error_radius_exact'][1]='0';variants.append(('error_box_radius_changed',bad))
        bad=deepcopy(report);bad['FE_sensitivities'].pop();variants.append(('case_omitted',bad))
        bad=deepcopy(report);bad['material_parameters_identified']=True;variants.append(('material_identification_claimed',bad))
        rows=[]
        for name,bad in variants:
            result=audit.check(bad,card,protocol,parent,parent_audit)
            assert result['status']=='FAIL' and result['errors'],name
            rows.append({'forgery':name,'denied':True,'errors':result['errors'][:12]})
        assert snapshot()==before
        write('blade-identifiability-forgeries.json',{'status':'PASS','denials':6,'registered_forgeries':rows,
              'pristine_baseline_checks':baseline['checks'],'canonical_outputs_modified':False,
              'reference_cache':'Every actual global spectrum and finite-difference spectrum computed on pristine baseline,then memoized.Algebra,FE readback,coverage,condition and proof-limit checks rerun.'})
        print('PASS6 scientific forgeries denied')


if __name__=='__main__':main()
