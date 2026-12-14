"""Postcapture exact scalar readback,structured refusals and presentation export."""
import argparse
from collections import Counter
from copy import deepcopy
import csv
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

O=Path(__file__).resolve().parents[4];E=Path(__file__).resolve().parent;S=O/'successors/continuum-spectrum-v1'
FREEZE='1431d6933da89aa943d9a99208e5cdcc32996fe5d1febf50bba1510d76a98fa4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):
    with (E/n).open('x') as f:json.dump(d,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def snapshot(excluded=()):return {str(p.relative_to(S)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)} for p in sorted(S.rglob('*')) if p.is_file() and str(p.relative_to(S)) not in excluded}
def key(v):return tuple(v[k] for k in ['nu','rpm','root_pitch_over_pi'])
def main():
    args=argparse.ArgumentParser();args.add_argument('mode',choices=['exact','forgeries','fnd','presentation']);args.add_argument('--study-sha256',required=True);args.add_argument('--audit-sha256');a=args.parse_args()
    assert sha(S/'freeze.json')==FREEZE and sha(S/'results/study.json')==a.study_sha256
    excluded={'results/first-audit-attempt.json','results/independent.json'} if a.mode=='forgeries' else set()
    before=snapshot(excluded);sys.path.insert(0,str(S));import study
    card,p,section,pairs,_=study.checked(FREEZE);report=study.load((S/'results/study.json').read_bytes())
    if a.mode!='forgeries':
        assert a.audit_sha256 and sha(S/'results/independent.json')==a.audit_sha256
        audit=study.load((S/'results/independent.json').read_bytes());assert audit['status']=='PASS'
    if a.mode=='exact':
        from upstream import PI,parameters
        count=0;models=0;proofs=0;screens=Counter();statuses=Counter();sources={key(v):v for v in pairs}
        def gate(ok):
            nonlocal count
            count+=1;assert ok,'exact predicate '+str(count)
        for case in report['cases']:
            par=parameters(card,section,*key(case));pl,ph=F(PI.lo),F(PI.hi);chi=F(par['chi'].lo);e=F(par['eta'].hi);Q=F(0) if par['eta'].hi==0 or F(case['root_pitch_over_pi']) in (0,F(1,2)) else e/2;M=1-F(par['chi'].hi)*par['d']*Q*Q
            for mode,obj in case['models'].items():
                models+=1
                for proof in obj['refinements']:
                    proofs+=1;lo,hi=map(F,proof['lambda_interval']);rl,rh=map(F,proof['Rayleigh_interval']);D=F(proof['anchor_residual_norm_squared_upper']);B=F(proof['second_eigenvalue_lower']);norm=F(proof['trial_norm_exact']);m=proof['cells']
                    gate(norm==sum(F(v)**2 for group in ['trial_axial_coefficients_exact','trial_torsion_coefficients_exact'] for v in proof[group])/2 and norm>0)
                    gate(0<lo<=hi and rh<B and D>=0);gate(lo<=max(F(proof['coercivity_first_lower']),rl-D/(B-rh)) and hi>=rh)
                    gate(F(proof['Rayleigh_midpoint_error_upper'])>=F(proof['energy_second_derivative_upper'])/(24*m*m*norm))
                    gate(all(F(v)>=0 for v in proof['residual_derivative_bounds_upper']))
                    if proof['method']=='zero_spin_exact_continuum_identity':gate(par['kappa'].hi==0 and par['chi'].lo>1 and lo<=pl*pl/4 and hi>=ph*ph/4 and D==0)
                    else:
                        axial=chi*(pl*pl/8-F(par['kappa'].hi)) if mode=='feedback' else chi*pl*pl/8
                        gate(B<=min(axial,9*M*pl*pl/4-e));gate(F(proof['coercivity_first_lower'])<=min(axial,M*pl*pl/4-e))
                lo,hi=map(F,obj['lambda_interval']);gate(lo==max(F(v['lambda_interval'][0]) for v in obj['refinements']) and hi==min(F(v['lambda_interval'][1]) for v in obj['refinements']))
                fl,fh=map(F,obj['frequency_interval_Hz']);sl,sh=map(F,par['scale'].dump());gate(fl*fl<=sl*lo/(4*ph*ph) and fh*fh>=sh*hi/(4*pl*pl))
            lo,hi=map(F,case['continuum_frequency_ratio_interval']);old=case['models']['reference']['lambda_interval'];new=case['models']['feedback']['lambda_interval']
            if par['kappa'].hi==0:gate(lo==hi==1 and case['paired_resolution']=='EXACT_ZERO_SPIN_CONTINUUM')
            else:
                gate(lo*lo<=F(new[0])/F(old[1]) and hi*hi>=F(new[1])/F(old[0]))
                expected='RESOLVED_CONTINUUM_INCREASE' if lo>1 else 'RESOLVED_CONTINUUM_DECREASE' if hi<1 else 'NUMERICALLY_UNRESOLVED';gate(case['paired_resolution']==expected)
            gate(case['source_static_screen']==sources[key(case)]['source_static_screen']);screens[case['source_static_screen']]+=1;statuses[case['paired_resolution']]+=1
        gate(models==72 and proofs==144)
        write('continuum-spectrum-exact-readback.json',{'status':'PASS','cases':36,'model_enclosures':models,'refinement_records':proofs,'exact_rational_predicates':count,'source_static_screen_counts':dict(screens),'paired_resolution_counts':dict(statuses),'scope':'Exact norms,midpoint allowances,coercivity/second-gap bounds,Temple endpoint inequalities,refinement intersections,time/frequency units and paired ratio readback. Differential residual integration is independently rerun by the frozen audit;this is not a formal checker.'})
    elif a.mode=='forgeries':
        import audit as checker
        mini=deepcopy(report);mini['cases']=[next(v for v in report['cases'] if key(v)==('1/3','6000','1/4'))];proto=deepcopy(p);proto.update(poisson_ratios=['1/3'],rotation_RPM=['6000'],root_pitch_over_pi=['1/4'])
        baseline=checker.check(mini,card,section,proto,pairs);assert baseline['status']=='PASS',baseline['errors'];variants=[]
        def change(n,fn):
            b=deepcopy(mini);fn(b);variants.append((n,b))
        def proof(b):return b['cases'][0]['models']['feedback']['refinements'][-1]
        change('ratio_erased',lambda b:b['cases'][0].__setitem__('continuum_frequency_ratio_interval',['1','1']))
        change('direction_forged',lambda b:b['cases'][0].__setitem__('paired_resolution','RESOLVED_CONTINUUM_DECREASE'))
        change('model_erased',lambda b:b['cases'][0]['models'].pop('reference'))
        change('refinement_erased',lambda b:b['cases'][0]['models']['feedback']['refinements'].pop())
        change('trial_forged',lambda b:proof(b)['trial_torsion_coefficients_exact'].__setitem__(0,'0'))
        change('residual_erased',lambda b:proof(b).__setitem__('anchor_residual_norm_squared_upper','0'))
        change('second_gap_forged',lambda b:proof(b).__setitem__('second_eigenvalue_lower','1000000'))
        change('quadrature_erased',lambda b:proof(b).__setitem__('Rayleigh_midpoint_error_upper','0'))
        change('strain_screen_forged',lambda b:b['cases'][0].__setitem__('source_static_screen','FAIL'))
        change('lambda_forged',lambda b:b['cases'][0]['models']['feedback'].__setitem__('lambda_interval',['-1','-1']))
        change('physical_admission_promoted',lambda b:b.__setitem__('physical_operating_points_admitted',True))
        change('formal_proof_promoted',lambda b:b.__setitem__('formal_proof_checker',True))
        rows=[]
        for name,b in variants:
            out=checker.check(b,card,section,proto,pairs);assert out['status']=='FAIL' and out['errors'],name;rows.append({'forgery':name,'denied':True,'structured_errors':out['errors']});print(name,'denied',flush=True)
        write('continuum-spectrum-forgeries.json',{'status':'PASS','negative_payloads':len(rows),'checks':rows,'pristine_selected_case_checks':baseline['checks'],'canonical_outputs_modified':False,'excluded_concurrent_full_audit_outputs':sorted(excluded),'stage_files_preserved_hash_bytes_string_ns':before,'scope':'One exposed nonlinear case,both models and both proof/control refinements;its own pristine audit must pass and every proof/control reruns without a per-case result cache. Full36-case audit is separate and need not be terminal when this job starts.'})
    elif a.mode=='fnd':
        sys.path.insert(0,str(O.parent/'research-contracts/src'));from research_contracts import validate
        obj={'schema_version':'0.1.0','artifact_id':'ae03-continuum-spectrum-v1','artifact_type':'ContinuousAxialTorsionFirstSpectra','project_id':'AE-03','producer_version':'1.0.0','evidence_class':'derived','payload_path':'successors/continuum-spectrum-v1/results/independent.json','payload_sha256':a.audit_sha256,'payload_schema':'ae03/continuum-spectrum-audit/1.0.0','units':{'frequency':'Hz','eigenvalue':'dimensionless','frequency_ratio':'dimensionless'},'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+sha(S/'study.py'),'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+a.study_sha256],'parent_artifact_ids':['ae03-centrifugal-feedback-v1.0.2','ae03-axial-torsion-v1']},'limitations':p['limits']+['FND checks raw integrity/structure,not mathematics,physics or authority.']}
        assert not validate(obj,'artifact',root=O);rows=[]
        for field,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','99')]:
            bad=deepcopy(obj);bad[field]=value;errors=validate(bad,'artifact',root=O);assert errors;rows.append({'field':field,'denied':True,'errors':errors})
        write('continuum-spectrum-v1.artifact.json',obj);write('continuum-spectrum-fnd.json',{'status':'PASS','envelopes':1,'tamper_denials':3,'checks':rows,'artifact_sha256':sha(E/'continuum-spectrum-v1.artifact.json'),'runtime':'existing Python3.12 only','base3_11_FND_executed':False,'new_dependencies_or_environments':0,'physics_or_operation_validated_by_FND':False})
    else:
        case_rows=[];model_rows=[];proof_rows=[];control_rows=[];statuses=Counter();screens=Counter();lookup={key(v):v for v in audit['reference_cases']}
        for case in report['cases']:
            ids=dict(zip(['nu','rpm','root_pitch_over_pi'],key(case)));lo,hi=case['continuum_frequency_ratio_interval']
            case_rows.append({**ids,'frequency_ratio_lower':lo,'frequency_ratio_upper':hi,'relative_frequency_change_lower_exact':str(F(lo)-1),'relative_frequency_change_upper_exact':str(F(hi)-1),'paired_resolution':case['paired_resolution'],'source_static_screen':case['source_static_screen'],'new_observation':False,'physical_operating_points_admitted':False});statuses[case['paired_resolution']]+=1;screens[case['source_static_screen']]+=1
            for mode,obj in case['models'].items():
                base={**ids,'model':mode};model_rows.append({**base,'lambda_lower':obj['lambda_interval'][0],'lambda_upper':obj['lambda_interval'][1],'frequency_Hz_lower':obj['frequency_interval_Hz'][0],'frequency_Hz_upper':obj['frequency_interval_Hz'][1],'new_static_solves':0,'formal_proof_checker':False})
                for proof in obj['refinements']:
                    proof_rows.append({**base,'cells':proof['cells'],'method':proof['method'],'lambda_lower':proof['lambda_interval'][0],'lambda_upper':proof['lambda_interval'][1],'Rayleigh_lower':proof['Rayleigh_interval'][0],'Rayleigh_upper':proof['Rayleigh_interval'][1],'trial_norm_exact':proof['trial_norm_exact'],'anchor_exact':proof['anchor_exact'],'anchor_residual_norm_squared_upper':proof['anchor_residual_norm_squared_upper'],'second_eigenvalue_lower':proof['second_eigenvalue_lower'],'Rayleigh_midpoint_error_upper':proof['Rayleigh_midpoint_error_upper']})
                for ctrl in lookup[key(case)][mode]['numerical_flux_controls']:control_rows.append({**base,**ctrl,'certified_point_value':False})
        filenames=['continuum-spectrum-cases.csv','continuum-spectrum-models.csv','continuum-spectrum-refinements.csv','continuum-spectrum-controls.csv']
        for name,rows in zip(filenames,[case_rows,model_rows,proof_rows,control_rows]):
            # No Python-literal sign lists in transport:encode that small field as JSON.
            for row in rows:
                if 'bracket_endpoint_signs' in row:row['bracket_endpoint_signs']=json.dumps(row['bracket_endpoint_signs'],separators=(',',':'))
            with (E/name).open('x',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        delta=[(F(v['relative_frequency_change_lower_exact']),F(v['relative_frequency_change_upper_exact'])) for v in case_rows];passed=[(F(v['relative_frequency_change_lower_exact']),F(v['relative_frequency_change_upper_exact'])) for v in case_rows if v['source_static_screen']=='PASS']
        summary={'status':'PASS','case_rows':len(case_rows),'model_rows':len(model_rows),'refinement_rows':len(proof_rows),'numerical_control_rows':len(control_rows),'CSV_sha256':{n:sha(E/n) for n in filenames},'paired_resolution_counts':dict(statuses),'source_static_screen_counts':dict(screens),'relative_frequency_change_envelope_exact':[str(min(v[0] for v in delta)),str(max(v[1] for v in delta))],'maximum_relative_frequency_change_upper_in_static_PASS_exact':str(max(v[1] for v in passed)),'maximum_relative_frequency_interval_width_exact':str(max((F(v['frequency_Hz_upper'])-F(v['frequency_Hz_lower']))/F(v['frequency_Hz_lower']) for v in model_rows)),'continuum_model_scope':True,'physical_confidence_interval':False,'new_observations_or_fits':0,'scope':'Source static errors,continuous energy/residual cell errors and spectral gap are included. Shared derivation/scalar/section/static proofs remain trusted;no physical accuracy or full rotor claim.'}
        write('continuum-spectrum-numerical-summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
    assert snapshot(excluded)==before
    print('PASS',a.mode,flush=True)
if __name__=='__main__':main()
