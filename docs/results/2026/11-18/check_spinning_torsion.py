"""Post-capture negatives, exact bound identities and FND integrity; no mutation of stage."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[4];E=Path(__file__).resolve().parent;S=OWNER/'successors/spinning-torsion-v1'
FREEZE='5614a228ccf387cbc8fc4f78f51a8ead738d9afc8bd3178d5696172dca7c4c77'
STUDY='6549f95554e72e43c60cd066a0aa5618e08549b322a923507b2ec4ae828fbb4d'
AUDIT='d7df70456ade0ab3a6a7fb33d2a16caffbd0ca6f75cf22ac08fdc93af00bb8a3'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):
    with (E/n).open('x') as f:json.dump(d,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def snapshot():return {str(p.relative_to(S)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)} for p in sorted(S.rglob('*')) if p.is_file()}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['forgeries','exact','fnd']);args=parser.parse_args()
    assert sha(S/'freeze.json')==FREEZE and sha(S/'results/study.json')==STUDY and sha(S/'results/independent.json')==AUDIT
    before=snapshot();sys.path.insert(0,str(S));import study
    card,p,sec=study.checked(FREEZE);report=study.load((S/'results/study.json').read_bytes());aud=study.load((S/'results/independent.json').read_bytes());assert aud['status']=='PASS'
    if args.mode=='forgeries':
        import audit
        row=next(c for c in report['cases'] if (c['nu'],c['rpm'],c['root_pitch_over_pi'])==('1/3','12000','1/4'))
        miniature=deepcopy(report);miniature['cases']=[row];protocol=deepcopy(p)
        protocol.update(poisson_ratios=['1/3'],rotation_RPM=['12000'],root_pitch_over_pi=['1/4'])
        pristine=audit.check(miniature,card,sec,protocol);assert pristine['status']=='PASS',pristine['errors']
        variants=[]
        def change(name,fn):
            b=deepcopy(miniature);fn(b);variants.append((name,b))
        change('spin_parameter_erased',lambda b:b['cases'][0]['parameters'].__setitem__('eta',['0','0']))
        change('profile_node_erased',lambda b:b['cases'][0]['meshes'][-1]['profile'].pop())
        change('unclosed_tip_promoted',lambda b:b['cases'][0]['meshes'][-1]['profile'].__setitem__(-1,str(float(row['meshes'][-1]['profile'][-1])+.03)))
        change('eigenvalue_forged',lambda b:b['cases'][0]['meshes'][-1].__setitem__('lambda_numerical','1000000'))
        change('frequency_conversion_forged',lambda b:b['cases'][0]['meshes'][-1].__setitem__('frequency_Hz_numerical','-1'))
        change('coarse_refinement_forged',lambda b:b['cases'][0]['meshes'][0]['profile'].__setitem__(-1,'1.4'))
        change('case_erased',lambda b:b['cases'].clear())
        change('case_duplicated',lambda b:b['cases'].append(deepcopy(row)))
        change('physical_validation_promoted',lambda b:b.__setitem__('empirical_validation',True))
        change('full_rotor_model_promoted',lambda b:b.__setitem__('coupled_spinning_blade_model',True))
        change('operating_authority_promoted',lambda b:b.__setitem__('control_authority','actuator'))
        change('iteration_cap_ignored',lambda b:b['cases'][0]['meshes'][-1].__setitem__('iterations',1000000))
        results=[]
        for name,b in variants:
            out=audit.check(b,card,sec,protocol);assert out['status']=='FAIL' and out['errors'],name
            results.append({'forgery':name,'denied':True,'structured_errors':out['errors']})
        write('spinning-torsion-forgeries.json',{'status':'PASS','negative_payloads':len(results),'checks':results,'scope':'One exposed nonlinear45-degree central-nu12000RPM case;all numeric/continuous checks rerun for each variant. Full36-case baseline is separately audited.','pristine_selected_case_checks':pristine['checks'],'canonical_outputs_modified':False})
    elif args.mode=='exact':
        import reference as r
        predicates=0
        def gate(ok):
            nonlocal predicates
            predicates+=1;assert ok
        for n in p['profile_elements']:
            for i,row in enumerate(r.weights(n)):
                s=F(i,n);gate(all(q>=0 for q in row));gate(sum(row)==s-s*s/2)
        for c,a in zip(report['cases'],aud['reference_cases']):
            gate(all(c[k]==a[k] for k in ['nu','rpm','root_pitch_over_pi']))
            proof=a['continuum_model_proof'];eq=proof['equilibrium'];sp=proof['spectrum'];par=r.params(card,sec,c['nu'],c['rpm'],c['root_pitch_over_pi'])
            eta_hi=F(par['eta'].hi);factor=F(eq['contraction_factor_upper']);gate(factor>=eta_hi/2 and factor<1)
            num=F(eq['nodal_map_residual_upper'])+F(eq['continuous_map_interpolation_error_upper']);error=F(eq['uniform_profile_error_upper_rad'])
            gate(error*(1-factor)>=num)
            low,hi=map(F,sp['lambda_interval']);gate(0<low<=hi)
            if sp['method']=='continuous_Rayleigh_Temple':
                rl,rh=map(F,sp['Rayleigh_interval']);v=F(sp['residual_variance_upper']);B=F(sp['second_eigenvalue_lower'])
                qlo,qhi=map(F,sp['potential_range']);pl,ph=F(par['pi'].lo),F(par['pi'].hi)
                lower=max(rl-v/(B-rh),pl*pl/4+qlo);upper=min(rh,ph*ph/4+qhi)
                gate(B>rh);gate(low<=lower and lower-low<=F('1e-55'))
                gate(hi>=upper and hi-upper<=F('1e-55'))
            fl,fu=map(F,proof['frequency_interval_Hz']);pi=par['pi'];scale=par['scale']
            gate(fl*fl*4*F(pi.hi)**2<=F(scale.lo)*low)
            gate(fu*fu*4*F(pi.lo)**2>=F(scale.hi)*hi)
            gate(c['parameters']['eta']==par['eta'].dump())
        write('spinning-torsion-exact-readback.json',{'status':'PASS','cases':36,'Green_kernel_rows':sum(n+1 for n in p['profile_elements']),'exact_rational_predicates':predicates,'scope':'Exact positive Green weights,contraction/error inequalities,Temple algebra and squared frequency endpoint identities;trig residual regeneration is covered by audit replay. No physical uncertainty.'})
    else:
        sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate
        envelope={'schema_version':'0.1.0','artifact_id':'ae03-spinning-torsion-v1','artifact_type':'IsolatedCentrifugalSectionTorsion','project_id':'AE-03','producer_version':'1.0.0','evidence_class':'derived','payload_path':'successors/spinning-torsion-v1/results/independent.json','payload_sha256':AUDIT,'payload_schema':'ae03/spinning-torsion-audit/1.0.0','units':{'angle':'rad','frequency':'Hz','rotation':'RPM','eigenvalue':'dimensionless'},'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+sha(S/'study.py'),'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+STUDY],'parent_artifact_ids':['ae03-torsion-observation-v1']},'limitations':p['limits']+['FND checks artifact structure and raw integrity,not physical or formal mathematical validity.']}
        assert not validate(envelope,'artifact',root=OWNER)
        checks=[]
        for key,val in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','99')]:
            bad=deepcopy(envelope);bad[key]=val;errors=validate(bad,'artifact',root=OWNER);assert errors;checks.append({'field':key,'denied':True,'errors':errors})
        write('spinning-torsion-v1.artifact.json',envelope)
        write('spinning-torsion-fnd.json',{'status':'PASS','runtime':'existing Python3.12 only','envelopes':1,'tamper_denials':3,'checks':checks,'artifact_sha256':sha(E/'spinning-torsion-v1.artifact.json'),'physics_validated_by_FND':False,'base3_11_FND_executed':False,'new_dependencies_or_environments':0})
    assert snapshot()==before
    print('PASS',args.mode)


if __name__=='__main__':main()
