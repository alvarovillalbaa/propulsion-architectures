"""Immutable replay,adversarial checks and exact saved error-box readback."""
import argparse
from copy import deepcopy
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from itertools import product
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OWNER=Path(__file__).resolve().parents[4]
EVIDENCE=Path(__file__).resolve().parent
STAGE=OWNER/'successors/torsion-observation-v1'
FREEZE='93ef4cacfcd80e3c956c66611fded6369687fe58a33e3d9cac30de24b55d698c'
STUDY='51a050e16a1e14291f1a0a947c3c4228d75f8378af46cc9e1197b298fed7a84a'
AUDIT='088cc07a3e5511ef2e7b3f133f96fcecd200aede4ab61196e9e5fd4b28a1ca08'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def snapshot():
    return {str(p.relative_to(STAGE)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)}
            for p in sorted(STAGE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}


def write(name,obj):
    with (EVIDENCE/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['replay','forgeries','exact']);a=parser.parse_args()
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
        write('torsion-observation-replay.json',{'status':'PASS','checks':rows,'stage_files_preserved_hash_bytes_string_ns':before,
              'new_dependencies_or_environments':0,'source_export_or_fresh_install':False})
        print('PASS4 exact replays;15 frozen files preserved')
    elif a.action=='forgeries':
        sys.path.insert(0,str(STAGE));import study;import audit;import reference
        card,p,parent,parent_audit=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes())
        def cached(fn):
            memo={}
            def wrapper(*args):
                key=repr(args)
                if key not in memo:memo[key]=fn(*args)
                return memo[key]
            return wrapper
        reference.section=cached(reference.section);reference.condition=cached(reference.condition)
        baseline=audit.check(report,card,p,parent,parent_audit);assert baseline['status']=='PASS',baseline['errors']
        variants=[]
        bad=deepcopy(report);bad['sections'][0]['J_lower_exact']=str(2*F(bad['sections'][0]['J_upper_exact']));variants.append(('section_lower_bound_forged',bad))
        bad=deepcopy(report)
        with localcontext() as c:
            c.prec=90;bad['torsional_predictions'][0]['prediction']['frequency_Hz']=str(2*D(bad['torsional_predictions'][0]['prediction']['frequency_Hz']))
        variants.append(('torsional_frequency_changed',bad))
        bad=deepcopy(report);bad['augmented_designs'][0]['design']['error_map_with_logQ_exact'][1][3]='0';variants.append(('geometry_nuisance_erased',bad))
        bad=deepcopy(report);bad['augmented_designs'][0]['design']['error_boxes'][0]['conditional_nu_linear_radius_exact']='0';variants.append(('nu_error_radius_forged',bad))
        bad=deepcopy(report);bad['augmented_designs'].pop();variants.append(('design_omitted',bad))
        bad=deepcopy(report);bad['material_parameters_identified']=True;variants.append(('material_calibration_claimed',bad))
        rows=[]
        for name,bad in variants:
            result=audit.check(bad,card,p,parent,parent_audit);assert result['status']=='FAIL' and result['errors'],name
            rows.append({'forgery':name,'denied':True,'errors':result['errors'][:12]})
        assert snapshot()==before
        write('torsion-observation-forgeries.json',{'status':'PASS','denials':6,'registered_forgeries':rows,'pristine_baseline_checks':baseline['checks'],
              'canonical_outputs_modified':False,'reference_cache':'All actual Prandtl sections and independent Gram roots evaluated on pristine baseline,then memoized;all identities,boxes,frequency/section bounds and proof limits rerun.'})
        print('PASS6 scientific forgeries denied')
    else:
        report=json.loads((STAGE/'results/study.json').read_text());predicates=0;vertices=0;boxes=0
        def check(ok):
            nonlocal predicates
            predicates+=1;assert ok
        check(len(report['augmented_designs'])==6)
        for row in report['augmented_designs']:
            d=row['design'];J=[list(map(F,v)) for v in d['J_exact']];V=[list(map(F,v)) for v in d['inverse_exact']]
            for i in range(3):
                for j in range(3):check(sum(J[i][k]*V[k][j] for k in range(3))==int(i==j))
            for r in d['full_material_J_exact']:check(sum(v*w for v,w in zip(map(F,r),map(F,d['remaining_common_scale_null_exact'])))==0)
            for r in d['extended_material_logQ_J_exact']:check(sum(v*w for v,w in zip(map(F,r),map(F,d['free_logQ_additional_null_exact'])))==0)
            M=[list(map(F,r)) for r in d['error_map_with_logQ_exact']];nr=list(map(F,d['conditional_nu_error_row_exact']))
            check(len(d['error_boxes'])==9)
            for box in d['error_boxes']:
                boxes+=1;epsilon=F(box['log_frequency_budget_exact']);gamma=F(box['log_Q_budget_exact']);limits=[epsilon]*3+[gamma]
                dimension=3 if gamma==0 else 4;values=[];nuvalues=[];check(len(box['corners'])==2**dimension)
                radii=list(map(F,box['group_error_radii_exact']));nu_radius=F(box['conditional_nu_linear_radius_exact'])
                for corner,sign in zip(box['corners'],product([-1,1],repeat=dimension)):
                    vertices+=1;e=list(map(F,corner['input_error_exact']));x=list(map(F,corner['group_error_exact']));v=F(corner['conditional_nu_linear_error_exact'])
                    check(e==[limits[i]*sign[i] if i<dimension else F(0) for i in range(4)])
                    for i in range(3):check(sum(J[i][j]*x[j] for j in range(3))+(e[3]/2 if i==2 else 0)==e[i])
                    for i in range(3):check(abs(x[i])<=radii[i])
                    check(v==(1+F(row['nu']))*(x[0]-x[1]));values.append(x);nuvalues.append(v)
                for i in range(3):
                    check(radii[i]==sum(abs(v)*w for v,w in zip(M[i],limits)))
                    check(radii[i]==max(abs(x[i]) for x in values))
                check(nu_radius==sum(abs(v)*w for v,w in zip(nr,limits)))
                check(nu_radius==max(map(abs,nuvalues)))
        assert (boxes,vertices)==(54,720) and snapshot()==before
        write('torsion-observation-exact-boxes.json',{'status':'PASS','augmented_Jacobians':6,'local_error_boxes':boxes,'exact_vertices':vertices,
              'exact_rational_predicates':predicates,'physical_uncertainty_or_nonlinear_inverse_certificate':False,
              'scope':'Exact identities of saved numerical observation Jacobians and local input boxes only.'})
        print('PASS exact boxes',predicates,'predicates;',vertices,'vertices')


if __name__=='__main__':main()
