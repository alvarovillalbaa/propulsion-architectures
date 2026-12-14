"""Fresh continuum proof reconstruction,exact readback and independent flux roots."""
from fractions import Fraction as F
import control
import study
from upstream import I,parameters

def check(report,card,section,p,pairs,progress=False):
    errors=[];count=0;references=[];proof_count=0;control_count=0
    def gate(ok,label):
        nonlocal count
        count+=1
        if not ok:errors.append(label)
    key=lambda v:tuple(v[k] for k in study.KEYS);expected=[(nu,rpm,pitch) for nu in p['poisson_ratios'] for rpm in p['rotation_RPM'] for pitch in p['root_pitch_over_pi']]
    flags={'two_field_continuum_model':True,'source_physics_changed':False,'full_rotor_model':False,'empirical_validation':False,'formal_proof_checker':False,'physical_operating_points_admitted':False,'material_parameters_identified':False,'control_authority':'none'}
    gate(set(report)=={'version','freeze_sha256','source_contract_sha256','parent_digests','cases','proof_limits',*flags},'report_shape')
    for k,v in flags.items():gate(report.get(k)==v and type(report.get(k))==type(v),'unsupported_claim:'+k)
    gate([key(v) for v in report.get('cases',[])]==expected,'case_coverage');source={key(v):v for v in pairs}
    for row in report.get('cases',[]):
        k=key(row);before=len(errors);previous=count;out=dict(zip(study.KEYS,k))
        try:
            par=parameters(card,section,*k);src=source[k];gate(set(row['models'])=={'reference','feedback'},'paired_model_coverage');models={}
            for mode in ['reference','feedback']:
                actual=study.prove_model(par,k[2],mode,src[mode],p);stored=row['models'][mode];gate(actual==stored,'continuous_proof_reconstruction:'+mode);models[mode]=actual
                gate(len(actual['refinements'])==len(p['proof_midpoint_cells']),'refinement_coverage')
                for proof in actual['refinements']:
                    proof_count+=1;lo,hi=map(F,proof['lambda_interval']);rl,rh=map(F,proof['Rayleigh_interval']);D=F(proof['anchor_residual_norm_squared_upper']);B=F(proof['second_eigenvalue_lower']);norm=F(proof['trial_norm_exact'])
                    gate(0<lo<=hi and rh<B,'positive_first_and_second_gap');gate(norm==sum(F(v)**2 for g in ['trial_axial_coefficients_exact','trial_torsion_coefficients_exact'] for v in proof[g])/2,'exact_trial_norm')
                    gate(D>=0 and lo<=max(F(proof['coercivity_first_lower']),rl-D/(B-rh)) and hi>=rh,'exact_Temple_readback')
                    gate(F(proof['Rayleigh_midpoint_error_upper'])>=F(proof['energy_second_derivative_upper'])/(24*proof['cells']**2*norm),'exact_midpoint_error_readback')
                lo,hi=map(F,actual['lambda_interval']);gate(lo==max(F(v['lambda_interval'][0]) for v in actual['refinements']) and hi==min(F(v['lambda_interval'][1]) for v in actual['refinements']),'refinement_intersection')
                controls=[]
                if par['kappa'].hi==0:
                    gate(all(v['method']=='zero_spin_exact_continuum_identity' for v in actual['refinements']),'zero_spin_identity')
                else:
                    field=control.Field(par,k[2],mode,src[mode]);anchor=float(src[mode]['root']['lambda_numerical'])
                    controls=[control.root(field,n,anchor) for n in p['control_RK4_cells']];control_count+=len(controls)
                    tolerance=F(p['numerical_control_relative_tolerance'])*max(F(1),abs((lo+hi)/2))
                    for v in controls:gate(lo-tolerance<=F(v['lambda_numerical'])<=hi+tolerance,'independent_flux_root_contrast')
                    gate(abs(F(controls[-1]['lambda_numerical'])-F(controls[0]['lambda_numerical']))<=tolerance,'independent_flux_root_refinement')
                out[mode]={'numerical_flux_controls':controls,'lambda_interval':actual['lambda_interval'],'frequency_interval_Hz':actual['frequency_interval_Hz']}
            ratio,status=study.pairing(par,models);gate(row['continuum_frequency_ratio_interval']==ratio and row['paired_resolution']==status,'continuous_pairing_readback');gate(row['source_static_screen']==src['source_static_screen'],'source_static_screen')
            out.update(continuum_frequency_ratio_interval=ratio,paired_resolution=status,source_static_screen=src['source_static_screen'])
        except Exception as exc:errors.append('case_refused:'+type(exc).__name__+':'+str(exc))
        out.update(checks=count-previous,errors=errors[before:]);references.append(out)
        if progress:
            import sys
            print(*k,'verified' if not out['errors'] else out['errors'],file=sys.stderr,flush=True)
    return {'status':'PASS' if not errors else 'FAIL','checks':count,'errors':errors,'reference_cases':references,'continuous_paired_cases':sum(not v['errors'] for v in references),'continuous_first_frequency_enclosures':2*sum(not v['errors'] for v in references),'recomputed_refinement_proofs':proof_count,'independent_numerical_flux_roots':control_count,'formal_proof_checker':False,'empirical_validation':False,'full_rotor_model':False,'physical_operating_points_admitted':False,'control_authority':'none','trust_boundary':'Inherited directed scalar arithmetic,source static enclosures,section and documented operator-domain/derivative/Temple derivation remain trusted. Fresh proof reconstruction and exact scalar inequality readback are not a formal checker. Flux shooting on nominal interpolated backgrounds is a numerical control,not physical calibration. Only the stated two-field continuous operators are enclosed.'}

