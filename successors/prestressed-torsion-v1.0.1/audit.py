"""Continuous-model readback, matched parent comparison and separate strain admission."""
from fractions import Fraction as F
import math
from arithmetic import I
import reference as r
import solver


def check_case(row,card,section,p,parent):
    count=0;errors=[]
    def gate(ok,label):
        nonlocal count
        count+=1
        if not ok:errors.append(label)
    try:
        gate(set(row)=={'nu','rpm','root_pitch_over_pi','parameters','meshes'},'case_shape')
        par=r.parameters(card,section,row['nu'],row['rpm'],row['root_pitch_over_pi'])
        gate(row['parameters']=={k:par[k].dump() for k in ['eta','scale','beta','cubic','prestrain_factor']},'dimensional_parameter_readback')
        gate(0<=par['eta'].lo<=par['eta'].hi<2,'strict_contraction')
        gate([v['elements'] for v in row['meshes']]==p['profile_elements'],'complete_meshes')
        fields={'elements','profile','iterations','last_update_rad','lambda_numerical','frequency_Hz_numerical','trial_sine_coefficients'}
        for mesh,n in zip(row['meshes'],p['profile_elements']):
            gate(set(mesh)==fields,'mesh_shape');gate(len(mesh['profile'])==n+1,'profile_coverage')
            gate(0<=mesh['iterations']<=200,'iteration_cap')
            gate(len(mesh['trial_sine_coefficients'])==3 and mesh['trial_sine_coefficients'][0]=='1','three_sine_trial')
        fine=row['meshes'][-1];coarse=row['meshes'][0]
        proof=r.certify(par,row['root_pitch_over_pi'],fine,p['integration_cells'],p['authored_max_abs_normal_strain'])
        err=F(proof['equilibrium']['uniform_profile_error_upper_rad']);gate(err<=F(p['max_uniform_profile_error_rad']),'continuous_equilibrium_error')
        fl,fu=map(F,proof['frequency_interval_Hz']);gate(0<fl<=fu and (fu-fl)/fl<=F(p['max_relative_frequency_enclosure_width']),'positive_narrow_frequency')
        ll,lu=map(F,proof['spectrum']['lambda_interval']);tol=F(p['numerical_lambda_control_tolerance'])
        gate(ll-tol<=F(fine['lambda_numerical'])<=lu+tol,'numerical_spectral_shoot_control')
        scale=(float(par['scale'].lo)+float(par['scale'].hi))/2
        gate(abs(float(fine['frequency_Hz_numerical'])-math.sqrt(scale*float(fine['lambda_numerical']))/(2*math.pi))<1e-10,'frequency_point_conversion')
        difference=max(abs(F(a)-F(b)) for a,b in zip(coarse['profile'],fine['profile'][::2]))
        gate(difference<=F(p['max_profile_refinement_gap_rad']),'profile_refinement')
        gap=abs(F(coarse['frequency_Hz_numerical'])-F(fine['frequency_Hz_numerical']))/F(fine['frequency_Hz_numerical'])
        gate(gap<=F(p['max_relative_frequency_refinement_gap']),'frequency_refinement')
        mid=lambda a:(float(a.lo)+float(a.hi))/2
        tip=solver.independent_tip(mid(par['eta']),float(F(row['root_pitch_over_pi']))*math.pi,float(par['ratio']),float(par['root']),mid(par['cubic']),p['independent_BVP_RK4_steps'])
        gate(abs(F(str(tip))-F(fine['profile'][-1]))<=err+F(p['numerical_BVP_control_tolerance_rad']),'independent_flux_BVP')
        gate(F(p['authored_max_abs_normal_strain'])==F(card['criteria']['max_normal_strain']),'inherited_authored_strain_limit')
        old=parent['continuum_model_proof'];ratio=I(*proof['frequency_interval_Hz'])/I(*old['frequency_interval_Hz'])
        twist=I(*proof['tip_elastic_twist_interval_rad'])-I(*old['tip_elastic_twist_interval_rad'])
        return {'checks':count,'errors':errors,'model_equilibrium_and_first_frequency_enclosed':not errors,
                'continuum_model_proof':proof,'independent_BVP_tip_rad':format(tip,'.17g'),
                'primary_profile_refinement_gap_rad':str(difference),'primary_frequency_refinement_relative_gap':str(gap),
                'matched_parent_frequency_ratio_interval':ratio.dump(),'matched_parent_tip_twist_difference_rad':twist.dump(),
                'authored_strain_screen_status':proof['strain_screen']['status']}
    except (KeyError,TypeError,ValueError,ArithmeticError,IndexError,OverflowError) as exc:
        gate(False,'case_refused:'+type(exc).__name__+':'+str(exc))
        return {'checks':count,'errors':errors,'model_equilibrium_and_first_frequency_enclosed':False}


def check(report,card,section,p,parents,progress=False):
    count=0;errors=[];out=[]
    def gate(ok,label):
        nonlocal count
        count+=1
        if not ok:errors.append(label)
    fields={'version','freeze_sha256','source_contract_sha256','cases','empirical_validation','material_parameters_identified','coupled_spinning_blade_model','axial_dynamic_model','physical_operating_points_admitted','control_authority','proof_limits'}
    gate(set(report)==fields,'report_shape')
    for key in ['empirical_validation','material_parameters_identified','coupled_spinning_blade_model','axial_dynamic_model','physical_operating_points_admitted']:gate(report.get(key) is False,'unsupported_claim:'+key)
    gate(report.get('control_authority')=='none' and report.get('proof_limits')==p['limits'],'authority_and_limits')
    expected=[(nu,rpm,pitch) for nu in p['poisson_ratios'] for rpm in p['rotation_RPM'] for pitch in p['root_pitch_over_pi']]
    gate(len(report['cases'])==len(expected),'full_case_count')
    lookup={(v['nu'],v['rpm'],v['root_pitch_over_pi']):v for v in parents}
    for row,key in zip(report['cases'],expected):
        gate(tuple(row.get(k) for k in ['nu','rpm','root_pitch_over_pi'])==key,'case_identity')
        result=check_case(row,card,section,p,lookup[key]);count+=result['checks'];errors.extend(result['errors'])
        out.append(dict(nu=key[0],rpm=key[1],root_pitch_over_pi=key[2],**result))
        if progress:
            import sys
            print(*key,result.get('authored_strain_screen_status','no-screen'),'errors',len(result['errors']),file=sys.stderr,flush=True)
    screens={label:sum(v.get('authored_strain_screen_status')==label for v in out) for label in ['PASS','FAIL','INDETERMINATE']}
    return {'status':'PASS' if not errors else 'FAIL','checks':count,'errors':errors,'reference_cases':out,
            'enclosed_model_cases':sum(v['model_equilibrium_and_first_frequency_enclosed'] for v in out),
            'authored_strain_screen_counts':screens,'physical_operating_points_admitted':False,
            'axial_dynamic_model':False,'coupled_spinning_blade_model':False,'empirical_validation':False,
            'formal_proof_checker':False,'control_authority':'none',
            'trust_boundary':'Inherited directed scalar kernel and section;new monotone constitutive residual,continuous midpoint/derivative bounds and three-sine Rayleigh/Temple calculation. Numerical Picard/spectral shooting versus separate flux BVP control share the point cubic inverse. Mathematical derivation and code remain trusted;not full rotor physics or physical validation. Authored normal-strain rejection is separate from mathematical solvability.'}
