"""Postcapture exact readback,scientific refusals,FND and presentation export."""
import argparse
from collections import Counter
from copy import deepcopy
import csv
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import sys

O=Path(__file__).resolve().parents[4];E=Path(__file__).resolve().parent;S=O/'successors/centrifugal-feedback-v1.0.2'
FREEZE='8315700ed6bd03ecdb6e9ce0d8c63b6f35867afd75cd63e85ed34685aac40c36'
STUDY='14fa26e3bdb2dcf9295d213fd26e1a5b42b8d6b03588df3ec8d3296b39a7f67c'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):
    with (E/n).open('x') as f:json.dump(d,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def snapshot():return {str(p.relative_to(S)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)} for p in sorted(S.rglob('*')) if p.is_file()}
def key(v):return tuple(v[k] for k in ['nu','rpm','root_pitch_over_pi'])
def main():
    args=argparse.ArgumentParser();args.add_argument('mode',choices=['exact','forgeries','fnd','presentation']);args.add_argument('--audit-sha256',required=True);a=args.parse_args()
    assert sha(S/'freeze.json')==FREEZE and sha(S/'results/study.json')==STUDY and sha(S/'results/independent.json')==a.audit_sha256
    before=snapshot();sys.path.insert(0,str(S));import study
    card,p,section,parents,_=study.checked(FREEZE);report=study.load((S/'results/study.json').read_bytes());audit=study.load((S/'results/independent.json').read_bytes());assert audit['status']=='PASS'
    if a.mode=='exact':
        from upstream import PI,parameters
        import bounds
        count=0;roots=0;screen=Counter();old={key(v):v for v in parents}
        def gate(ok):
            nonlocal count
            count+=1;assert ok,'exact predicate '+str(count)
        for row,ref in zip(report['cases'],audit['reference_cases']):
            gate(key(row)==key(ref));par=bounds.parameters(parameters(card,section,*key(row)))
            eq=ref['equilibrium'];co=ref['consequences'];W,L,det,margin=bounds.domain(par)
            aa,bb,cc,dd=map(F,eq['L_upper']);rw,rt=[sum(F(v[i]) for v in [eq['nodal_residual_upper'],eq['midpoint_error_upper'],eq['interpolation_error_upper']]) for i in [0,1]]
            determinant=(1-aa)*(1-dd)-bb*cc;ew=F(eq['uniform_extension_error_upper']);et=F(eq['uniform_pitch_error_upper_rad'])
            gate(aa+bb<1 and cc+dd<1 and determinant>0);gate(F(eq['determinant_lower'])<=determinant)
            gate(ew>=((1-dd)*rw+bb*rt)/determinant);gate(et>=(cc*rw+(1-aa)*rt)/determinant)
            gate(ew<=F(p['uniform_extension_error_cap']) and et<=F(p['uniform_pitch_error_cap_rad']))
            fine=row['meshes'][-1];w=list(map(F,fine['extension_profile']));gate(w[0]==0 and min(w)>=0 and max(w)<=F(eq['invariant_extension_upper']))
            integral=sum((x+y)/(2*fine['cells']) for x,y in zip(w,w[1:]));nlo,nhi=map(F,co['root_mean_fiber_strain_interval'])
            gate(nlo<=F(par['kappa'].lo)*(par['root']+F(1,2)+integral-ew));gate(nhi>=F(par['kappa'].hi)*(par['root']+F(1,2)+integral+ew))
            tiplo,tiphi=map(F,co['tip_extension_over_L_interval']);gate(tiplo<=w[-1]-ew and tiphi>=w[-1]+ew)
            Q=F(0) if par['eta'].hi==0 or F(row['root_pitch_over_pi']) in (0,F(1,2)) else F(par['eta'].hi)/2
            gate(F(co['root_corner_strain_witness_lower'])>=0 and F(co['root_corner_strain_witness_lower'])<=max(F(0),nlo))
            gate(F(co['global_fiber_strain_upper'])>=nhi+par['d']*Q*Q)
            status=co['authored_strain_screen'];screen[status]+=1
            if status=='PASS':gate(F(co['global_fiber_strain_upper'])<=F(p['authored_strain_threshold']))
            elif status=='FAIL':gate(F(co['root_corner_strain_witness_lower'])>F(p['authored_strain_threshold']))
            else:gate(status=='INDETERMINATE')
            pl,ph=F(PI.lo),F(PI.hi);cl,ch=map(F,par['chi'].dump());kl,kh=map(F,par['kappa'].dump());eta=F(par['eta'].hi)
            low,high=map(F,co['continuum_lambda1_interval']);gate(0<low<=min(cl*(pl*pl/8-kh),(1-ch*par['d']*Q*Q)*pl*pl/4-eta))
            gate(high>=(1+ch*nhi+3*F(par['cubic'].hi)*Q*Q+ch*par['d']*Q*Q)*ph*ph/4+eta)
            omega2=(PI*F(row['rpm'])/30).square();gl,gh=map(F,co['axial_spin_tangent_coefficient_interval']);sl,sh=map(F,par['scale'].dump());gate(gl*sl<=F(omega2.lo)<=F(omega2.hi)<=gh*sh)
            oldstrain=old[key(row)]['static']['continuum_model_proof']['strain_screen']['tip_extension_over_span_interval'];dl,dh=map(F,ref['tip_extension_difference_to_parent_interval'])
            gate(dl<=tiplo-F(oldstrain[1]) and dh>=tiphi-F(oldstrain[0]))
            for space,proof,previous in zip(row['spaces'],ref['spaces'],old[key(row)]['finite_spaces']):
                m=space['order_per_field'];gate(m==proof['order_per_field']);ids=list(range(m))+list(range(12,12+m));gate(space['matrix']==[[row['spaces'][-1]['matrix'][i][j] for j in ids] for i in ids])
                for i,(root,cert) in enumerate(zip(space['coupled_roots'],proof['coupled_eigenvalue_enclosures'])):
                    point=F(root['lambda_numerical']);delta=F(p['matrix_eigenvalue_relative_radius'])*max(F(1),abs(point));gate(list(map(F,cert['lambda_interval_exact']))==[point-delta,point+delta]);gate(cert['inertia_at_endpoints']==[i,i+1]);roots+=1
                schur=proof['massless_Schur_enclosure'];point=F(space['massless_finite_Schur_lambda1_numerical']);delta=F(p['matrix_eigenvalue_relative_radius'])*max(F(1),abs(point));gate(list(map(F,schur['lambda_interval_exact']))==[point-delta,point+delta]);gate(schur['inertia_at_endpoints']==[0,1]);roots+=1
                lo,hi=map(F,proof['frequency_ratio_to_dead_load_finite_interval']);nl,nh=map(F,proof['coupled_eigenvalue_enclosures'][0]['lambda_interval_exact']);ol,oh=map(F,previous['coupled_eigenvalue_enclosures'][0]['lambda_interval_exact'])
                gate(lo*lo<=nl/oh and hi*hi>=nh/ol)
                gate(proof['exact_zero_spin_continuum_identity']==(par['kappa'].hi==0))
        gate(roots==540);write('centrifugal-feedback-exact-readback.json',{'status':'PASS','cases':36,'exact_rational_predicates':count,'finite_root_enclosures_read_back':roots,'authored_static_strain_counts':dict(screen),'scope':'Exact rational contraction/error,unit,screen,energy bound,nesting and endpoint/index readback. Recomputed inertia is the separate frozen audit/replay. Broad continuum first bounds do not resolve finite parent contrasts in the continuum.'})
    elif a.mode=='forgeries':
        import audit as checker
        mini=deepcopy(report);mini['cases']=[next(v for v in report['cases'] if key(v)==('1/3','6000','1/4'))]
        proto=deepcopy(p);proto.update(poisson_ratios=['1/3'],rotation_RPM=['6000'],root_pitch_over_pi=['1/4'])
        baseline=checker.check(mini,card,section,proto,parents);assert baseline['status']=='PASS',baseline['errors'];variants=[]
        def change(name,fn):
            x=deepcopy(mini);fn(x);variants.append((name,x))
        change('feedback_erased',lambda x:x.__setitem__('reference_load_feedback_retained',False))
        change('axial_spin_tangent_erased',lambda x:x.__setitem__('axial_spin_tangent_retained',False))
        change('kappa_erased',lambda x:x['cases'][0]['parameters'].__setitem__('kappa',['0','0']))
        change('extension_erased',lambda x:x['cases'][0]['meshes'][-1].__setitem__('extension_profile',['0']*257))
        change('pitch_forged',lambda x:x['cases'][0]['meshes'][-1]['pitch_profile'].__setitem__(0,'0.8'))
        change('axial_tangent_matrix_forged',lambda x:x['cases'][0]['spaces'][-1]['matrix'][0].__setitem__(0,'1000000'))
        change('torsion_matrix_forged',lambda x:x['cases'][0]['spaces'][-1]['matrix'][12].__setitem__(12,'1000000'))
        change('root_forged',lambda x:x['cases'][0]['spaces'][-1]['coupled_roots'][0].__setitem__('lambda_numerical','1000000'))
        change('vector_forged',lambda x:x['cases'][0]['spaces'][-1]['coupled_roots'][0]['vector'].__setitem__(0,'1'))
        change('space_erased',lambda x:x['cases'][0]['spaces'].pop())
        change('physical_admission_promoted',lambda x:x.__setitem__('physical_operating_points_admitted',True))
        change('full_rotor_promoted',lambda x:x.__setitem__('full_rotor_model',True))
        rows=[]
        for label,forged in variants:
            result=checker.check(forged,card,section,proto,parents);assert result['status']=='FAIL' and result['errors'],label
            rows.append({'forgery':label,'denied':True,'structured_errors':result['errors']});print(label,'denied',flush=True)
        write('centrifugal-feedback-forgeries.json',{'status':'PASS','negative_payloads':len(rows),'checks':rows,'pristine_selected_case_checks':baseline['checks'],'canonical_outputs_modified':False,'scope':'One exposed nonlinear centralnu6000RPM45degree case,three spaces;proof and matrix checks rerun without a cache. Full36-case audit is separate.'})
    elif a.mode=='fnd':
        sys.path.insert(0,str(O.parent/'research-contracts/src'));from research_contracts import validate
        envelope={'schema_version':'0.1.0','artifact_id':'ae03-centrifugal-feedback-v1.0.2','artifact_type':'DisplacedRadiusAxialTorsion','project_id':'AE-03','producer_version':'1.0.2','evidence_class':'derived','payload_path':'successors/centrifugal-feedback-v1.0.2/results/independent.json','payload_sha256':a.audit_sha256,'payload_schema':'ae03/centrifugal-feedback-audit/1.0.2','units':{'frequency':'Hz','eigenvalue':'dimensionless','strain':'dimensionless'},'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+sha(S/'study.py'),'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+STUDY],'parent_artifact_ids':['ae03-axial-torsion-v1']},'limitations':p['limits']+['FND checks raw integrity and structure,not scientific or physical validity.']}
        assert not validate(envelope,'artifact',root=O);rows=[]
        for field,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','99')]:
            bad=deepcopy(envelope);bad[field]=value;errors=validate(bad,'artifact',root=O);assert errors;rows.append({'field':field,'denied':True,'errors':errors})
        write('centrifugal-feedback-v1.0.2.artifact.json',envelope);write('centrifugal-feedback-fnd.json',{'status':'PASS','envelopes':1,'tamper_denials':3,'checks':rows,'runtime':'existing Python3.12 only','base3_11_FND_executed':False,'artifact_sha256':sha(E/'centrifugal-feedback-v1.0.2.artifact.json'),'new_dependencies_or_environments':0,'physics_or_operation_validated_by_FND':False})
    else:
        static=[];finite=[];spectra=[];counts=Counter();finest=Counter();screens=Counter();oldscreen=Counter()
        for row,ref in zip(report['cases'],audit['reference_cases']):
            ids=dict(zip(['nu','rpm','root_pitch_over_pi'],key(row)));par=row['parameters'];eq=ref['equilibrium'];co=ref['consequences']
            st={**ids,'uniform_extension_error_upper':eq['uniform_extension_error_upper'],'uniform_pitch_error_upper_rad':eq['uniform_pitch_error_upper_rad'],'authored_static_screen':co['authored_strain_screen'],'parent_static_screen':ref['parent_static_screen'],'root_corner_strain_witness_lower':co['root_corner_strain_witness_lower'],'global_fiber_strain_upper':co['global_fiber_strain_upper'],'empirical_validation':False,'physical_operating_points_admitted':False}
            for prefix,value in [('kappa',par['kappa']),('tip_extension_over_L',co['tip_extension_over_L_interval']),('root_mean_fiber_strain',co['root_mean_fiber_strain_interval']),('reference_dead_load_root_strain',ref['reference_dead_load_root_strain_interval']),('tip_extension_difference_to_parent',ref['tip_extension_difference_to_parent_interval']),('continuum_first_frequency_Hz',co['continuum_frequency_interval_Hz'])]:
                for k,v in zip(['lower','upper'],value):st[prefix+'_'+k]=v
            static.append(st);screens[co['authored_strain_screen']]+=1;oldscreen[ref['parent_static_screen']]+=1
            for space,proof in zip(row['spaces'],ref['spaces']):
                base={**ids,'order_per_field':space['order_per_field']};ratio=proof['frequency_ratio_to_dead_load_finite_interval'];bounds0=proof['coupled_eigenvalue_enclosures'][0]['lambda_interval_exact']
                finite.append({**base,'finite_lambda1_lower':bounds0[0],'finite_lambda1_upper':bounds0[1],'finite_frequency_ratio_to_parent_lower':ratio[0],'finite_frequency_ratio_to_parent_upper':ratio[1],'paired_resolution':proof['paired_resolution'],'finite_lambda1_numerical':space['coupled_roots'][0]['lambda_numerical'],'exact_zero_spin_continuum_identity':proof['exact_zero_spin_continuum_identity'],'continuum_shift_resolved':False})
                counts[proof['paired_resolution']]+=1
                if space['order_per_field']==12:finest[proof['paired_resolution']]+=1
                scale=(float(par['scale'][0])+float(par['scale'][1]))/2
                for index,(root,cert) in enumerate(zip(space['coupled_roots'],proof['coupled_eigenvalue_enclosures']),1):
                    spectra.append({**base,'mode_index':index,'lambda_lower':cert['lambda_interval_exact'][0],'lambda_upper':cert['lambda_interval_exact'][1],'lambda_numerical':root['lambda_numerical'],'frequency_Hz_numerical':format(math.sqrt(scale*float(root['lambda_numerical']))/(2*math.pi),'.17g'),'axial_mass_fraction_numerical':root['axial_mass_fraction_numerical'],'observed_mode_assignment':False,'continuum_point_frequency_certified':False})
        names=['centrifugal-feedback-static.csv','centrifugal-feedback-finite-spaces.csv','centrifugal-feedback-spectra.csv']
        for name,rows in zip(names,[static,finite,spectra]):
            with (E/name).open('x',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        intervals=[(F(v['finite_frequency_ratio_to_parent_lower'])-1,F(v['finite_frequency_ratio_to_parent_upper'])-1) for v in finite]
        summary={'status':'PASS','static_rows':len(static),'finite_space_rows':len(finite),'finite_spectrum_rows':len(spectra),'CSV_sha256':{n:sha(E/n) for n in names},'authored_static_strain_counts':dict(screens),'parent_static_strain_counts':dict(oldscreen),'paired_resolution_counts':dict(counts),'finest_paired_resolution_counts':dict(finest),'finite_relative_frequency_change_envelope_exact':[str(min(v[0] for v in intervals)),str(max(v[1] for v in intervals))],'maximum_uniform_extension_error_exact':str(max(F(v['uniform_extension_error_upper']) for v in static)),'maximum_uniform_pitch_error_rad_exact':str(max(F(v['uniform_pitch_error_upper_rad']) for v in static)),'maximum_scaled_independent_matrix_gap':max(float(v['maximum_scaled_independent_matrix_gap']) for v in audit['reference_cases']),'continuum_shift_resolved':False,'scope':'Conditional continuous static and broad first-frequency bounds. Signed spectral comparisons certify serialized finite matrices only;no resolved continuum contrast or physical calibration.'}
        write('centrifugal-feedback-numerical-summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
    assert snapshot()==before
    print('PASS',a.mode,flush=True)
if __name__=='__main__':main()
