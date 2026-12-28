"""Bounded immutable replay,forgery refusal and exact shared-geometry readback."""
import argparse
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OWNER=Path(__file__).resolve().parents[4]
EVIDENCE=Path(__file__).resolve().parent
STAGE=OWNER/'successors/shared-geometry-v1'
FREEZE='37a1c0b1e3f7da362a57006b234a55ae44fba3a3670ba7950ee023eff26ac7c6'
STUDY='a1ed4147818fc1c9a586b9765e46e9be8bfdd84798ad06c0444fa204ef6421e1'
AUDIT='02eceec05cb15e3b66156673a281b0182b03d4f28b17cef0bdff8b0cc80e1e84'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():return {str(p.relative_to(STAGE)):dict(sha256=sha(p),bytes=p.stat().st_size,mtime_ns=str(p.stat().st_mtime_ns)) for p in sorted(STAGE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
def write(name,obj):
    with (EVIDENCE/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['replay','forgeries','exact']);a=p.parse_args()
    assert sha(STAGE/'freeze.json')==FREEZE and sha(STAGE/'results/study.json')==STUDY and sha(STAGE/'results/independent.json')==AUDIT
    before=snapshot()
    if a.action=='replay':
        checks=[]
        for label,exe in [('3.12',sys.executable),('3.11','/opt/homebrew/bin/python3.11')]:
            for action in ['replay','audit-replay']:
                cmd=[exe,'-B',str(STAGE/'study.py'),action,'--freeze-sha256',FREEZE,'--study-sha256',STUDY]
                if action=='audit-replay':cmd+=['--audit-sha256',AUDIT]
                out=subprocess.run(cmd,cwd=OWNER,text=True,capture_output=True)
                checks.append(dict(runtime=label,action=action,exit_code=out.returncode,stdout=out.stdout,stderr=out.stderr))
                assert out.returncode==0,checks[-1]
        assert snapshot()==before
        write('shared-geometry-replay.json',dict(status='PASS',checks=checks,stage_files_preserved_hash_bytes_string_ns=before,new_dependencies_or_environments=0,source_export_or_fresh_install=False))
        print('PASS4 exact replays;15 frozen files preserved')
    elif a.action=='forgeries':
        sys.path.insert(0,str(STAGE));import study;import audit;import reference;import geometry
        card,protocol,parents=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes())
        def cached(fn):
            memo={}
            def wrapper(*args):
                key=repr(args)
                if key not in memo:memo[key]=fn(*args)
                return memo[key]
            return wrapper
        for module,name in [(reference,'polynomial_geometry'),(reference,'prandtl_shape'),(reference,'finite_controls'),(geometry,'fe_geometry')]:setattr(module,name,cached(getattr(module,name)))
        pristine=audit.check(report,card,protocol,parents);assert pristine['status']=='PASS',pristine['errors']
        variants=[]
        bad=deepcopy(report);bad['FE_geometry'][0]['geometry_row_exact'][3]='0';variants.append(('hub_derivative_erased',bad))
        bad=deepcopy(report);bad['torsion_shape'][0]['geometry_row_exact'][2]='0';variants.append(('chord_torsion_derivative_erased',bad))
        bad=deepcopy(report);box=next(b for b in bad['designs'][0]['design']['error_boxes'] if b['profile']=='common_scale');box['nu_error_row_exact'][-1]='1';variants.append(('common_scale_cancellation_erased',bad))
        bad=deepcopy(report);bad['designs'][0]['design']['error_boxes'][0]['target_radii_exact'][3]='0';variants.append(('nu_radius_zeroed',bad))
        bad=deepcopy(report);bad['designs'].pop();variants.append(('design_omitted',bad))
        bad=deepcopy(report);bad['material_parameters_identified']=True;variants.append(('material_calibration_claimed',bad))
        checks=[]
        for name,bad in variants:
            out=audit.check(bad,card,protocol,parents);assert out['status']=='RETAINED_FAILURE' and out['errors'],name
            checks.append(dict(forgery=name,denied=True,errors=out['errors'][:12]))
        assert snapshot()==before
        write('shared-geometry-forgeries.json',dict(status='PASS',denials=len(checks),registered_forgeries=checks,pristine_baseline_checks=pristine['checks'],canonical_outputs_modified=False,reference_cache='Actual pristine FE/polynomial readbacks,Prandtl bounds and32 fresh geometry spectra evaluated once then memoized;every exact matrix,null,geometry chain rule,witness and full5040-vertex box audit reruns for variants.'))
        print('PASS6 scientific forgeries denied')
    else:
        sys.path.insert(0,str(STAGE));import geometry as g
        report=json.loads((STAGE/'results/study.json').read_text());protocol=json.loads((STAGE/'protocol.json').read_text())
        predicates=boxes=vertices=0
        def check(ok):
            nonlocal predicates
            predicates+=1;assert ok
        check(len(report['designs'])==6)
        for outer in report['designs']:
            model=outer['design'];J=[list(map(F,row)) for row in model['material_J_exact']];H=[list(map(F,row)) for row in model['geometry_J_exact']]
            inverse=[list(map(F,row)) for row in model['inverse_exact']]
            for i in range(3):
                for j in range(3):check(sum(J[i][k]*inverse[k][j] for k in range(3))==int(i==j))
            for vector in model['full_null_vectors_exact']:
                for row in model['full_J_exact']:check(sum(F(a)*F(b) for a,b in zip(row,vector))==0)
            for box in model['error_boxes']:
                boxes+=1;prof=next(p for p in protocol['geometry_profiles'] if p['name']==box['profile']);R,_=g.profile(prof['name'],prof['log_budget'])
                budgets=list(map(F,box['input_budgets_exact']));M=[list(map(F,row)) for row in box['error_map_exact']];maxima=[F(0)]*4
                for signs in product((-1,1),repeat=len(budgets)):
                    vertices+=1;x=[v*s for v,s in zip(budgets,signs)];groups=[sum(a*b for a,b in zip(row,x)) for row in M]
                    geometry=[sum(a*b for a,b in zip(row,x[3:])) for row in R]
                    for i in range(3):check(sum(J[i][j]*groups[j] for j in range(3))+sum(H[i][j]*geometry[j] for j in range(4))==x[i])
                    nu=(1+F(outer['nu']))*(groups[0]-groups[1]);check(nu==sum(F(a)*b for a,b in zip(box['nu_error_row_exact'],x)))
                    for i,value in enumerate([*groups,nu]):maxima[i]=max(maxima[i],abs(value))
                for a,b in zip(maxima,box['target_radii_exact']):check(a==F(b))
        check((boxes,vertices)==(72,5040));assert snapshot()==before
        write('shared-geometry-exact-boxes.json',dict(status='PASS',augmented_Jacobians=6,local_error_boxes=boxes,exact_vertices=vertices,exact_rational_predicates=predicates,physical_uncertainty_or_nonlinear_inverse_certificate=False,scope='All saved local Jacobians,inverse equations and authored geometry-box vertices;no empirical or continuum uncertainty certificate.'))
        print('PASS exact boxes',predicates,'predicates',vertices,'vertices')


if __name__=='__main__':main()
