"""Scientific refusal, rational theorem/root readback and FND integrity."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

O=Path(__file__).resolve().parents[4];E=Path(__file__).resolve().parent;S=O/'successors/axial-torsion-v1'
FREEZE='f20b81494a42f88a252c815eb288959af8a34eaacd47bb5f06438461a2f35a57'
STUDY='8751c620526573fce7b5bfe543ec1574aeb73e707ff5d017de5080a5f1ea5246'
AUDIT='25afb1e9180448aa813a3e7d7af2f77ff022407ba239b2ad157239064742b54a'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):
    with (E/n).open('x') as f:json.dump(d,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def snap():return {str(p.relative_to(S)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)} for p in sorted(S.rglob('*')) if p.is_file()}


def main():
    args=argparse.ArgumentParser();args.add_argument('mode',choices=['forgeries','exact','fnd']);a=args.parse_args()
    assert sha(S/'freeze.json')==FREEZE and sha(S/'results/study.json')==STUDY and sha(S/'results/independent.json')==AUDIT
    before=snap();sys.path.insert(0,str(S));import study
    card,p,section,parents,_=study.checked(FREEZE);report=study.load((S/'results/study.json').read_bytes());aud=study.load((S/'results/independent.json').read_bytes());assert aud['status']=='PASS'
    if a.mode=='forgeries':
        import audit
        mini=deepcopy(report);mini['cases']=[next(v for v in report['cases'] if (v['nu'],v['rpm'],v['root_pitch_over_pi'])==('1/3','6000','1/4'))]
        proto=deepcopy(p);proto.update(poisson_ratios=['1/3'],rotation_RPM=['6000'],root_pitch_over_pi=['1/4'])
        pristine=audit.check(mini,card,section,proto,parents);assert pristine['status']=='PASS',pristine['errors'];variants=[]
        def change(name,fn):
            b=deepcopy(mini);fn(b);variants.append((name,b))
        change('axial_stiffness_erased',lambda b:b['cases'][0]['parameters'].__setitem__('chi',['0','0']))
        change('mass_normalization_erased',lambda b:b['cases'][0]['parameters'].__setitem__('d_exact','0'))
        change('matrix_entry_forged',lambda b:b['cases'][0]['spaces'][-1]['matrix'][0].__setitem__(0,'1000000'))
        change('matrix_asymmetry',lambda b:b['cases'][0]['spaces'][-1]['matrix'][0].__setitem__(1,'1'))
        change('wrong_eigenvalue',lambda b:b['cases'][0]['spaces'][-1]['coupled_roots'][0].__setitem__('lambda_numerical','1000000'))
        change('wrong_vector',lambda b:b['cases'][0]['spaces'][-1]['coupled_roots'][0]['vector'].__setitem__(0,'1'))
        change('axial_participation_forged',lambda b:b['cases'][0]['spaces'][-1]['coupled_roots'][0].__setitem__('axial_mass_fraction_numerical','1'))
        change('massless_comparator_forged',lambda b:b['cases'][0]['spaces'][-1].__setitem__('massless_finite_Schur_lambda1_numerical','10000'))
        change('space_erased',lambda b:b['cases'][0]['spaces'].pop())
        change('case_erased',lambda b:b['cases'].clear())
        change('physical_admission_promoted',lambda b:b.__setitem__('physical_operating_points_admitted',True))
        change('full_rotor_promoted',lambda b:b.__setitem__('full_rotor_model',True))
        out=[]
        for name,b in variants:
            result=audit.check(b,card,section,proto,parents);assert result['status']=='FAIL' and result['errors'],name
            out.append({'forgery':name,'denied':True,'structured_errors':result['errors']})
        write('axial-torsion-forgeries.json',{'status':'PASS','negative_payloads':len(out),'checks':out,'pristine_selected_case_checks':pristine['checks'],'scope':'One exposed nonlinear centralnu6000RPM45degree case with all three spaces;every proof/matrix/shape check reruns. Full36-case audit is separate.','canonical_outputs_modified':False})
    elif a.mode=='exact':
        from upstream import parameters,PI
        count=0;matrix_roots=0;lookup={(v['nu'],v['rpm'],v['root_pitch_over_pi']):v for v in parents};screens={'PASS':0,'FAIL':0,'INDETERMINATE':0}
        def gate(ok):
            nonlocal count
            count+=1;assert ok
        for case,ref in zip(report['cases'],aud['reference_cases']):
            key=tuple(case[k] for k in ['nu','rpm','root_pitch_over_pi']);gate(all(case[k]==ref[k] for k in ['nu','rpm','root_pitch_over_pi']))
            par=parameters(card,section,*key);co=ref['continuum'];eta=F(par['eta'].hi);root=par['root'];q=eta/2;T2=q+eta*par['ratio']*(root+1)*q
            H=F(co['slave_displacement_operator_norm_upper']);c=F(co['resolvent_factor_upper']);gap=F(co['axial_first_gap_lower']);U=F(co['parent_lambda1_upper_exact']);ratio=F(co['frequency_ratio_to_parent_interval'][0])
            gate(0<U<gap);gate(c>=1/(1-U/gap));gate(0<ratio<=1);gate(F(co['two_field_coercivity_lower'])>0)
            if co['exact_zero_coupling']:gate(H==0 and ratio==1 and not co['strict_softening_proved'])
            else:
                gate(H*H>=par['d']*(q+2*T2/F(PI.lo))**2)
                gate(ratio*ratio*(1+c*H*H)<=1)
                gate(co['strict_softening_proved'])
            parent=lookup[key];gate(co['parent_authored_strain_screen']==parent['authored_strain_screen_status']);screens[co['parent_authored_strain_screen']]+=1
            old=parent['continuum_model_proof']['frequency_interval_Hz'];new=co['first_coupled_frequency_interval_Hz']
            gate(F(new[0])<=F(old[0])*ratio and F(new[1])==F(old[1]))
            # Exact unit identity:chi*scale=E/(rho L²),with interval dependence disclosed.
            target=F(card['material']['youngs_modulus_Pa'])/(F(card['material']['density_kg_m3'])*par['L']**2)
            gate(F(par['chi'].lo)*F(par['scale'].lo)<=target<=F(par['chi'].hi)*F(par['scale'].hi))
            for rec,proof in zip(case['spaces'],ref['spaces']):
                gate(rec['order_per_field']==proof['order_per_field']);m=rec['order_per_field'];ids=list(range(m))+list(range(12,12+m))
                gate(rec['matrix']==[[case['spaces'][-1]['matrix'][i][j] for j in ids] for i in ids])
                for i,(row,cert) in enumerate(zip(rec['coupled_roots'],proof['coupled_eigenvalue_enclosures'])):
                    point=F(row['lambda_numerical']);delta=F(p['matrix_eigenvalue_relative_radius'])*max(F(1),abs(point));lo,hi=map(F,cert['lambda_interval_exact'])
                    gate((lo,hi)==(point-delta,point+delta));gate(cert['inertia_at_endpoints']==[i,i+1]);matrix_roots+=1
                for field,label in [('massless_finite_Schur_lambda1_numerical','massless_Schur_enclosure'),('projected_scalar_QS_lambda1_numerical','projected_scalar_QS_enclosure')]:
                    point=F(rec[field]);delta=F(p['matrix_eigenvalue_relative_radius'])*max(F(1),abs(point));gate(list(map(F,proof[label]['lambda_interval_exact']))==[point-delta,point+delta]);gate(proof[label]['inertia_at_endpoints']==[0,1]);matrix_roots+=1
        gate(matrix_roots==648);gate(screens=={'PASS':27,'FAIL':9,'INDETERMINATE':0})
        write('axial-torsion-exact-readback.json',{'status':'PASS','cases':36,'finite_root_enclosures_read_back':matrix_roots,'exact_rational_predicates':count,'inherited_static_strain_screen_counts':screens,'scope':'Exact theorem inequality,unit identity,nesting and stored root-endpoint/index readback. Exact inertia recomputation is the separate frozen audit and replay;finite roots are not continuum point bounds.'})
    else:
        sys.path.insert(0,str(O.parent/'research-contracts/src'));from research_contracts import validate
        envelope={'schema_version':'0.1.0','artifact_id':'ae03-axial-torsion-v1','artifact_type':'ReferenceLoadAxialTorsionDynamics','project_id':'AE-03','producer_version':'1.0.0','evidence_class':'derived','payload_path':'successors/axial-torsion-v1/results/independent.json','payload_sha256':AUDIT,'payload_schema':'ae03/axial-torsion-audit/1.0.0','units':{'frequency':'Hz','eigenvalue':'dimensionless','mass_fraction':'dimensionless'},'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+sha(S/'study.py'),'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+STUDY],'parent_artifact_ids':['ae03-prestressed-torsion-v1.0.1']},'limitations':p['limits']+['FND checks raw artifact integrity and structure,not mathematical or physical validity.']}
        errors=validate(envelope,'artifact',root=O);assert not errors,errors;checks=[]
        for k,v in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','99')]:
            bad=deepcopy(envelope);bad[k]=v;errors=validate(bad,'artifact',root=O);assert errors;checks.append({'field':k,'denied':True,'errors':errors})
        write('axial-torsion-v1.artifact.json',envelope);write('axial-torsion-fnd.json',{'status':'PASS','runtime':'existing Python3.12 only','envelopes':1,'tamper_denials':3,'checks':checks,'artifact_sha256':sha(E/'axial-torsion-v1.artifact.json'),'physics_or_operation_validated_by_FND':False,'base3_11_FND_executed':False,'new_dependencies_or_environments':0})
    assert snap()==before
    print('PASS',a.mode)


if __name__=='__main__':main()
