"""Bounded scientific negatives, rational bound identities and artifact integrity."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

O=Path(__file__).resolve().parents[4];E=Path(__file__).resolve().parent;S=O/'successors/prestressed-torsion-v1.0.1'
FREEZE='2c8ec2e215090dc65fa6e1f14b809d66402c48a8ea77f949280c98e648b89b2e'
STUDY='13fbee3e0000c6c0f3603576da781ce3579039f264b63f0098696ae5af0f3b3b'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):
    with (E/n).open('x') as f:json.dump(d,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def snap():return {str(p.relative_to(S)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)} for p in sorted(S.rglob('*')) if p.is_file()}


def main():
    arg=argparse.ArgumentParser();arg.add_argument('mode',choices=['forgeries','exact','fnd']);arg.add_argument('--audit-sha256',required=True);a=arg.parse_args()
    assert sha(S/'freeze.json')==FREEZE and sha(S/'results/study.json')==STUDY and sha(S/'results/independent.json')==a.audit_sha256
    before=snap();sys.path.insert(0,str(S));import study
    card,p,section,parents=study.checked(FREEZE);report=study.load((S/'results/study.json').read_bytes());audit=study.load((S/'results/independent.json').read_bytes());assert audit['status']=='PASS'
    if a.mode=='forgeries':
        import audit as check
        import reference as r
        miniature=deepcopy(report);miniature['cases']=[next(c for c in report['cases'] if (c['nu'],c['rpm'],c['root_pitch_over_pi'])==('1/3','6000','1/4'))]
        protocol=deepcopy(p);protocol.update(poisson_ratios=['1/3'],rotation_RPM=['6000'],root_pitch_over_pi=['1/4'])
        original=r.certify;cache={}
        def cached(par,pitch,mesh,m,limit):
            key=(tuple(sorted((k,tuple(v.dump()) if hasattr(v,'dump') else str(v)) for k,v in par.items())),pitch,json.dumps(mesh,sort_keys=True),m,limit)
            if key not in cache:cache[key]=original(par,pitch,mesh,m,limit)
            return cache[key]
        r.certify=cached
        pristine=check.check(miniature,card,section,protocol,parents);assert pristine['status']=='PASS',pristine['errors']
        variants=[]
        def change(n,fn):
            d=deepcopy(miniature);fn(d);variants.append((n,d))
        change('cubic_coefficient_erased',lambda d:d['cases'][0]['parameters'].__setitem__('cubic',['0','0']))
        change('preload_strain_erased',lambda d:d['cases'][0]['parameters'].__setitem__('prestrain_factor',['0','0']))
        change('profile_node_erased',lambda d:d['cases'][0]['meshes'][-1]['profile'].pop())
        change('unclosed_tip_promoted',lambda d:d['cases'][0]['meshes'][-1]['profile'].__setitem__(-1,'1.2'))
        change('trial_erased',lambda d:d['cases'][0]['meshes'][-1].__setitem__('trial_sine_coefficients',['0','0','0']))
        change('spectral_anchor_forged',lambda d:d['cases'][0]['meshes'][-1].__setitem__('lambda_numerical','1000000'))
        change('frequency_forged',lambda d:d['cases'][0]['meshes'][-1].__setitem__('frequency_Hz_numerical','-1'))
        change('case_erased',lambda d:d['cases'].clear())
        change('case_duplicated',lambda d:d['cases'].append(deepcopy(d['cases'][0])))
        change('axial_dynamics_promoted',lambda d:d.__setitem__('axial_dynamic_model',True))
        change('physical_points_promoted',lambda d:d.__setitem__('physical_operating_points_admitted',True))
        change('physical_validation_promoted',lambda d:d.__setitem__('empirical_validation',True))
        results=[]
        for name,d in variants:
            out=check.check(d,card,section,protocol,parents);assert out['status']=='FAIL' and out['errors'],name
            results.append({'forgery':name,'denied':True,'structured_errors':out['errors']})
        write('prestressed-torsion-forgeries.json',{'status':'PASS','negative_payloads':len(results),'checks':results,'pristine_selected_case_checks':pristine['checks'],'scope':'One exposed central-nu6000RPM45degree nonlinear case;full36-case baseline is separately audited.','reference_cache':'Only identical source/mesh/trial certificates memoized;changed profile/trial/anchor gets fresh proof. All shape,numeric,BVP,scope and admission checks rerun.','canonical_outputs_modified':False})
    elif a.mode=='exact':
        import reference as r
        predicates=0;screens={'PASS':0,'FAIL':0,'INDETERMINATE':0};lookup={(v['nu'],v['rpm'],v['root_pitch_over_pi']):v for v in parents}
        def gate(ok):
            nonlocal predicates
            predicates+=1;assert ok
        g=card['geometry'];L,c,t=map(F,[g['span_m'],g['chord_m'],g['thickness_m']]);A=c*t;Ip=A*(c*c+t*t)/12;F4=A*((c**4+t**4)/80+c*c*t*t/72)
        gate(F4-Ip*Ip/A==A*(c**4+t**4)/180)
        for row,ref in zip(report['cases'],audit['reference_cases']):
            gate(all(row[k]==ref[k] for k in ['nu','rpm','root_pitch_over_pi']))
            par=r.parameters(card,section,row['nu'],row['rpm'],row['root_pitch_over_pi']);pr=ref['continuum_model_proof'];sp=pr['spectrum'];eq=pr['equilibrium'];screen=pr['strain_screen']
            trial=list(map(F,row['meshes'][-1]['trial_sine_coefficients']));gate(F(sp['trial_norm_exact'])==sum(x*x for x in trial)/2)
            eta=F(par['eta'].hi);b=F(par['cubic'].hi);factor=F(eq['contraction_factor_upper']);gate(factor>=eta/2 and factor<1)
            numerator=sum(F(eq[k]) for k in ['nodal_map_residual_upper','quadrature_error_upper','interpolation_error_upper'])
            error=F(eq['uniform_profile_error_upper_rad'])
            if eq['method']!='exact_constant_model_equilibrium':gate(error*(1-factor)>=numerator)
            lo,hi=map(F,sp['lambda_interval']);gate(0<lo<=hi)
            if sp['method']!='zero_spin_exact_model_identity':
                rl,rh=map(F,sp['Rayleigh_interval']);B=F(sp['second_eigenvalue_lower']);D=F(sp['anchor_residual_norm_squared_upper'])
                pl,pu=F(par['pi'].lo),F(par['pi'].hi);root=par['root'];K0=1+eta*par['ratio']*((root+1)**2-root**2)/2+3*b*(eta/2)**2
                lower=max(rl-D/(B-rh),pl*pl/4-eta);upper=min(rh,K0*pu*pu/4+eta)
                gate(B>rh);gate(lo<=lower and lower-lo<F('1e-55'));gate(hi>=upper and hi-upper<F('1e-55'))
            fl,fu=map(F,pr['frequency_interval_Hz']);gate(fl*fl*4*F(par['pi'].hi)**2<=F(par['scale'].lo)*lo);gate(fu*fu*4*F(par['pi'].lo)**2>=F(par['scale'].hi)*hi)
            root=par['root'];d=(root+1)**2-root**2;n0lo=F(par['prestrain_factor'].lo)*d;n0hi=F(par['prestrain_factor'].hi)*d
            a0,b0=map(F,screen['preload_root_strain_interval']);gate(a0<=n0lo and b0>=n0hi)
            limit=F(p['authored_max_abs_normal_strain']);upperstrain=F(screen['global_abs_fiber_normal_strain_upper'])
            expected='FAIL' if a0>limit else 'PASS' if upperstrain<=limit else 'INDETERMINATE';gate(screen['status']==expected==ref['authored_strain_screen_status']);screens[expected]+=1
            q=F(0) if F(row['root_pitch_over_pi']) in (0,F(1,2)) or row['rpm']=='0' else eta/2
            corr=par['Ip_over_A']*q*q/(2*L*L);el,eu=map(F,screen['tip_extension_over_span_interval'])
            gate(el<=F(par['prestrain_factor'].lo)*(root+F(2,3))-corr);gate(eu>=F(par['prestrain_factor'].hi)*(root+F(2,3)))
            old=lookup[row['nu'],row['rpm'],row['root_pitch_over_pi']]['continuum_model_proof'];ol,ou=map(F,old['frequency_interval_Hz']);rl,ru=map(F,ref['matched_parent_frequency_ratio_interval'])
            gate(rl<=fl/ou and ru>=fu/ol)
        gate(screens==audit['authored_strain_screen_counts'])
        write('prestressed-torsion-exact-readback.json',{'status':'PASS','cases':36,'exact_rational_predicates':predicates,'authored_strain_screen_counts':screens,'scope':'Exact section variance,trial norms,continuous residual/Temple algebra,squared frequency endpoints,root witness/mean-extension bounds and matched parent ratios. Trig regeneration is separate audit replay;no physical uncertainty.'})
    else:
        sys.path.insert(0,str(O.parent/'research-contracts/src'));from research_contracts import validate
        envelope={'schema_version':'0.1.0','artifact_id':'ae03-prestressed-torsion-v1.0.1','artifact_type':'QuasistaticPrestressedTorsion','project_id':'AE-03','producer_version':'1.0.1','evidence_class':'derived','payload_path':'successors/prestressed-torsion-v1.0.1/results/independent.json','payload_sha256':a.audit_sha256,'payload_schema':'ae03/prestressed-torsion-audit/1.0.1','units':{'angle':'rad','frequency':'Hz','rotation':'RPM','strain':'dimensionless'},'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+sha(S/'study.py'),'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+STUDY],'parent_artifact_ids':['ae03-spinning-torsion-v1']},'limitations':p['limits']+['FND checks raw integrity and structure,not physical validity or operating admission.']}
        gate=validate(envelope,'artifact',root=O);assert not gate,gate;checks=[]
        for k,v in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','99')]:
            bad=deepcopy(envelope);bad[k]=v;errors=validate(bad,'artifact',root=O);assert errors;checks.append({'field':k,'denied':True,'errors':errors})
        write('prestressed-torsion-v1.artifact.json',envelope);write('prestressed-torsion-fnd.json',{'status':'PASS','runtime':'existing Python3.12 only','envelopes':1,'tamper_denials':3,'checks':checks,'artifact_sha256':sha(E/'prestressed-torsion-v1.artifact.json'),'physics_or_operation_validated_by_FND':False,'base3_11_FND_executed':False,'new_dependencies_or_environments':0})
    assert snap()==before
    print('PASS',a.mode)


if __name__=='__main__':main()
