"""Recompute continuous static certificates and exact finite-pencil indices."""
from fractions import Fraction as F
import math
import bounds
import control
import feedback
from upstream import parameters,I,PI,axial_reference as ar

KEYS=('nu','rpm','root_pitch_over_pi')
def key(v):return tuple(v[k] for k in KEYS)
def mid(x):return (float(x.lo)+float(x.hi))/2
def check(report,card,section,p,parents,progress=False):
    errors=[];total=0;references=[];root_count=0;inertias=0
    def gate(ok,label):
        nonlocal total
        total+=1
        if not ok:errors.append(label)
    expected=[(nu,rpm,pitch) for nu in p['poisson_ratios'] for rpm in p['rotation_RPM'] for pitch in p['root_pitch_over_pi']]
    flags={'axial_inertia_retained':True,'reference_load_feedback_retained':True,'axial_spin_tangent_retained':True,'full_rotor_model':False,'empirical_validation':False,'material_parameters_identified':False,'physical_operating_points_admitted':False,'higher_continuum_point_eigenfrequencies_certified':False,'control_authority':'none'}
    gate(set(report)=={'version','freeze_sha256','source_contract_sha256','parent_study_sha256','cases','proof_limits',*flags},'report_shape')
    for k,v in flags.items():gate(report.get(k)==v and type(report.get(k))==type(v),'unsupported_or_missing_claim:'+k)
    gate([key(v) for v in report.get('cases',[])]==expected,'case_coverage')
    old={key(v):v for v in parents}
    for row in report.get('cases',[]):
        before=len(errors);k=key(row);count_before=total
        out=dict(zip(KEYS,k))
        try:
            par=bounds.parameters(parameters(card,section,*k));constant=par['eta'].hi==0 or F(k[2]) in (0,F(1,2))
            params={n:par[n].dump() for n in ['kappa','eta','chi','cubic','scale','beta']};params['d_exact']=str(par['d']);params['root_exact']=str(par['root'])
            gate(row['parameters']==params,'parameter_and_spin_readback')
            meshes=row['meshes'];gate([v['cells'] for v in meshes]==p['static_meshes'],'static_mesh_coverage')
            fine=meshes[-1];w,t=fine['extension_profile'],fine['pitch_profile'];n=fine['cells']
            gate(len(w)==n+1 and len(t)==n+1 and all(len(v['extension_profile'])==v['cells']+1 and len(v['pitch_profile'])==v['cells']+1 for v in meshes),'profile_shape')
            gate(all(v['iterations']<=p['maximum_static_iterations'] and F(v['last_change'])<=F(p['static_iteration_tolerance']) for v in meshes),'static_iteration_gate')
            field=bounds.Field(par,k[2],w,t);eq=field.equilibrium(p['proof_midpoint_cells']);co=field.consequences(eq,p['authored_strain_threshold'])
            gate(F(eq['uniform_extension_error_upper'])<=F(p['uniform_extension_error_cap']),'extension_enclosure_gate')
            gate(F(eq['uniform_pitch_error_upper_rad'])<=F(p['uniform_pitch_error_cap_rad']),'pitch_enclosure_gate')
            gate(F(co['continuum_lambda1_interval'][0])>0,'continuous_two_field_coercivity')
            point=[mid(par[x]) for x in ['kappa','eta','chi']]+[float(par['d']),mid(par['cubic']),float(par['root']),mid(par['beta'])]
            shot=control.shoot(*point,p['reference_RK4_cells'],constant)
            mismatchw=max(abs(float(v)-shot[i*(p['reference_RK4_cells']//n)][0]) for i,v in enumerate(w))
            mismatcht=max(abs(float(v)-shot[i*(p['reference_RK4_cells']//n)][2]) for i,v in enumerate(t))
            gate(mismatchw<=float(p['independent_static_absolute_tolerance']),'independent_RK4_extension')
            gate(mismatcht<=float(p['independent_static_absolute_tolerance']),'independent_RK4_pitch')
            gate(abs(shot[-1][1])<1e-11 and abs(shot[-1][3])<1e-11,'independent_tip_fluxes')
            out.update(equilibrium=eq,consequences=co,independent_static_extension_gap=feedback.text(mismatchw),independent_static_pitch_gap_rad=feedback.text(mismatcht))
            if constant:
                analytic=bounds.analytic_rod(par)
                for label in ['tip_extension_over_L_interval','root_mean_fiber_strain_interval']:
                    lo,hi=map(F,co[label]);a,b=map(F,analytic[label]);gate(lo<=a<=b<=hi,'analytic_rotating_rod_inclusion')
                out['analytic_rod_control']=analytic
            maxorder=p['basis_orders'][-1];fineK=row['spaces'][-1]['matrix']
            ref=control.GaussField(w,t,*point[:6],constant);refK=control.matrix(ref,maxorder,p['reference_Gauss_cells'])
            matrix_gap=max(abs(float(x)-y)/max(1,abs(y)) for a,b in zip(fineK,refK) for x,y in zip(a,b))
            gate(matrix_gap<=float(p['independent_matrix_relative_tolerance']),'independent_unexpanded_Gauss_matrix')
            out['maximum_scaled_independent_matrix_gap']=feedback.text(matrix_gap)
            gate([v['order_per_field'] for v in row['spaces']]==p['basis_orders'],'space_coverage')
            spaces=[]
            for space,previous in zip(row['spaces'],old[k]['finite_spaces']):
                m=space['order_per_field'];K=space['matrix'];ids=list(range(m))+list(range(maxorder,maxorder+m))
                gate(K==[[fineK[i][j] for j in ids] for i in ids],'exact_nested_projection')
                gate(len(K)==2*m and all(len(v)==2*m for v in K),'matrix_shape')
                gate(ar.inertia(K,0,[1]*(2*m))==0,'exact_finite_positive_definiteness');inertias+=1
                for i in range(m):
                    expected_axial=mid(par['chi'])*(((2*i+1)*math.pi/2)**2-mid(par['kappa']))
                    gate(abs(float(K[i][i])-expected_axial)/max(1,abs(expected_axial))<1e-14,'axial_spin_tangent_diagonal')
                certs=[];gate(len(space['coupled_roots'])==4,'indexed_root_coverage')
                for i,root in enumerate(space['coupled_roots']):
                    cert=ar.enclose(K,root['lambda_numerical'],i,[1]*(2*m),p['matrix_eigenvalue_relative_radius']);certs.append(cert);root_count+=1;inertias+=2
                    gate(cert['inertia_at_endpoints']==[i,i+1],'exact_indexed_root')
                    vec=list(map(F,root['vector']));lam=F(root['lambda_numerical']);norm=sum(x*x for x in vec)
                    gate(len(vec)==2*m and abs(norm-1)<F(p['vector_norm_tolerance']),'vector_normalization')
                    residual=sum((sum(F(a)*b for a,b in zip(line,vec))-lam*x)**2 for line,x in zip(K,vec))
                    gate(residual<F(p['vector_residual_norm_tolerance'])**2,'exact_vector_residual')
                    gate(abs(sum(x*x for x in vec[:m])-F(root['axial_mass_fraction_numerical']))<F('1e-13'),'axial_mass_fraction')
                    gate(abs(float(residual)**.5-float(root['matrix_residual_norm']))<1e-8,'saved_residual_readback')
                schur=ar.enclose(K,space['massless_finite_Schur_lambda1_numerical'],0,[0]*m+[1]*m,p['matrix_eigenvalue_relative_radius']);root_count+=1;inertias+=2
                oldcert=previous['coupled_eigenvalue_enclosures'][0]['lambda_interval_exact'];newcert=certs[0]['lambda_interval_exact']
                lo=(I(newcert[0])/I(oldcert[1])).sqrt();hi=(I(newcert[1])/I(oldcert[0])).sqrt()
                ratio=[str(lo.lo),str(hi.hi)];status='RESOLVED_FINITE_INCREASE' if F(ratio[0])>1 else 'RESOLVED_FINITE_DECREASE' if F(ratio[1])<1 else 'NUMERICALLY_UNRESOLVED'
                if par['kappa'].hi==0:
                    analytic=PI.square()/4
                    gate(par['chi'].lo>1,'zero_spin_continuum_axial_gap')
                    gate(F(newcert[0])<=F(analytic.lo)<=F(analytic.hi)<=F(newcert[1]),'new_zero_spin_analytic_root_inclusion')
                    gate(F(oldcert[0])<=F(analytic.lo)<=F(analytic.hi)<=F(oldcert[1]),'parent_zero_spin_analytic_root_inclusion')
                spaces.append({'order_per_field':m,'coupled_eigenvalue_enclosures':certs,'massless_Schur_enclosure':schur,'frequency_ratio_to_dead_load_finite_interval':ratio,'paired_resolution':status,'exact_zero_spin_continuum_identity':par['kappa'].hi==0})
            out['spaces']=spaces
            oldstrain=old[k]['static']['continuum_model_proof']['strain_screen']
            out['parent_static_screen']=old[k]['static']['authored_strain_screen_status']
            out['reference_dead_load_root_strain_interval']=(par['kappa']*(par['root']+F(1,2))).dump()
            out['tip_extension_difference_to_parent_interval']=(I(co['tip_extension_over_L_interval'][0],co['tip_extension_over_L_interval'][1])-I(*oldstrain['tip_extension_over_span_interval'])).dump()
        except Exception as exc:errors.append('case_refused:'+type(exc).__name__+':'+str(exc))
        out.update(checks=total-count_before,errors=errors[before:]);references.append(out)
        if progress:
            import sys
            print(*k,'verified' if not out['errors'] else out['errors'],file=sys.stderr,flush=True)
    return {'status':'PASS' if not errors else 'FAIL','checks':total,'errors':errors,'reference_cases':references,'continuous_equilibria_enclosed':sum(not v['errors'] and 'equilibrium' in v for v in references),'finite_root_enclosures':root_count,'exact_integer_inertia_evaluations':inertias,'axial_inertia_retained':True,'reference_load_feedback_retained':True,'axial_spin_tangent_retained':True,'full_rotor_model':False,'empirical_validation':False,'formal_proof_checker':False,'physical_operating_points_admitted':False,'control_authority':'none','trust_boundary':'Two-component sup-norm contraction and Young/Poincare bounds use inherited directed scalar arithmetic and a trusted derivation. Separate RK4/bracketed-cubic and Gauss/unexpanded tangent are numerical controls. Exact Bareiss indices certify serialized finite pencils only,excluding quadrature,background and spatial errors. No physical calibration or qualified operating state.'}

