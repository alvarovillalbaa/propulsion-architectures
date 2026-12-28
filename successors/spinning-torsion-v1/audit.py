"""Readback of the numerical study with continuous model enclosures."""
from fractions import Fraction as F
import math
from intervals import I
import reference as r


def check_case(row,card,section,p):
    checks=0;errors=[]
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    try:
        gate(set(row)=={'nu','rpm','root_pitch_over_pi','parameters','meshes'},'case_shape')
        par=r.params(card,section,row['nu'],row['rpm'],row['root_pitch_over_pi'])
        expected={k:par[k].dump() for k in ['eta','beta','scale']}
        gate(row['parameters']==expected,'dimensional_parameter_readback')
        gate(par['eta'].hi<2,'strict_contraction')
        gate([m['elements'] for m in row['meshes']]==p['profile_elements'],'mesh_coverage')
        for mesh,n in zip(row['meshes'],p['profile_elements']):
            gate(set(mesh)=={'elements','profile','iterations','last_update_rad','lambda_numerical','frequency_Hz_numerical'},'mesh_shape')
            gate(len(mesh['profile'])==n+1,'profile_coverage')
            gate(0<=mesh['iterations']<=p['maximum_Picard_iterations'],'iteration_cap')
            gate(all(math.isfinite(float(x)) for x in mesh['profile']),'finite_profile')
        fine=row['meshes'][-1];coarse=row['meshes'][0]
        proof=r.certify(par,row['root_pitch_over_pi'],fine['profile'],p['integration_cells'])
        error=F(proof['equilibrium']['uniform_profile_error_upper_rad'])
        gate(error<=F(p['maximum_uniform_profile_error_rad']),'continuous_profile_error_gate')
        lam=I(*proof['spectrum']['lambda_interval']);freq=I(*proof['frequency_interval_Hz'])
        gate(lam.lo>0 and F(freq.hi-freq.lo)/F(freq.lo)<=F(p['maximum_relative_frequency_enclosure_width']),'positive_narrow_spectrum')
        point=F(fine['lambda_numerical']);tol=F(p['numerical_eigenvalue_control_absolute_tolerance'])
        gate(F(lam.lo)-tol<=point<=F(lam.hi)+tol,'numerical_shoot_inside_enclosure_with_declared_control_tolerance')
        scale=(float(par['scale'].lo)+float(par['scale'].hi))/2
        pointf=float(fine['frequency_Hz_numerical'])
        gate(abs(pointf-math.sqrt(scale*float(point))/(2*math.pi))<1e-10,'frequency_point_conversion')
        gap=max(abs(F(a)-F(b)) for a,b in zip(coarse['profile'],fine['profile'][::2]))
        gate(gap<=F(p['maximum_profile_refinement_gap_rad']),'profile_refinement')
        fgap=abs(F(coarse['frequency_Hz_numerical'])-F(fine['frequency_Hz_numerical']))/F(fine['frequency_Hz_numerical'])
        gate(fgap<=F(p['maximum_relative_frequency_refinement_gap']),'frequency_refinement')
        eta=(float(par['eta'].lo)+float(par['eta'].hi))/2;beta=float(F(row['root_pitch_over_pi']))*math.pi
        tip=r.shoot_equilibrium(eta,beta,p['independent_BVP_RK4_steps'])
        gate(abs(F(str(tip))-F(fine['profile'][-1]))<=error+F(p['numerical_BVP_control_absolute_tolerance_rad']),'independent_initial_slope_BVP')
        # A separate exact unit identity guards the coefficient of the spin term.
        g=card['geometry'];L,c,t=map(F,[g['span_m'],g['chord_m'],g['thickness_m']])
        Ip=c*t*(c*c+t*t)/12;delta=c*t*(c*c-t*t)/12
        target=(par['pi']*F(row['rpm'])/30).square()*delta/Ip
        identity=par['eta']*par['scale']
        gate(max(identity.lo,target.lo)<=min(identity.hi,target.hi),'exact_spin_scale_identity')
        return dict(checks=checks,errors=errors,model_equilibrium_and_first_frequency_enclosed=not errors,
                    continuum_model_proof=proof,independent_BVP_tip_rad=format(tip,'.17g'),
                    primary_profile_refinement_gap_rad=str(gap),primary_frequency_refinement_relative_gap=str(fgap))
    except (KeyError,TypeError,ValueError,ArithmeticError,IndexError,OverflowError) as exc:
        gate(False,'case_refused:'+type(exc).__name__+':'+str(exc))
        return dict(checks=checks,errors=errors,model_equilibrium_and_first_frequency_enclosed=False)


def check(report,card,section,p):
    count=0;errors=[];refs=[]
    def gate(ok,label):
        nonlocal count
        count+=1
        if not ok:errors.append(label)
    keys={'version','freeze_sha256','source_contract_sha256','cases','empirical_validation','material_parameters_identified','coupled_spinning_blade_model','control_authority','proof_limits'}
    gate(set(report)==keys,'study_shape')
    for k in ['empirical_validation','material_parameters_identified','coupled_spinning_blade_model']:
        gate(report.get(k) is False,'unsupported_claim:'+k)
    gate(report.get('control_authority')=='none' and report.get('proof_limits')==p['limits'],'authority_and_limits')
    expected=[(nu,rpm,pitch) for nu in p['poisson_ratios'] for rpm in p['rotation_RPM'] for pitch in p['root_pitch_over_pi']]
    gate(len(report['cases'])==len(expected),'complete_case_count')
    for row,key in zip(report['cases'],expected):
        gate(tuple(row.get(k) for k in ['nu','rpm','root_pitch_over_pi'])==key,'ordered_case_identity')
        out=check_case(row,card,section,p);count+=out['checks'];errors.extend(out['errors'])
        refs.append(dict(nu=key[0],rpm=key[1],root_pitch_over_pi=key[2],**out))
    admitted=sum(v['model_equilibrium_and_first_frequency_enclosed'] for v in refs)
    return dict(status='PASS' if not errors else 'FAIL',checks=count,errors=errors,reference_cases=refs,
                enclosed_model_cases=admitted,empirical_validation=False,coupled_spinning_blade_model=False,
                formal_proof_checker=False,control_authority='none',
                trust_boundary='Primary float Picard and RK4 spectral shooting;reference directed Decimal rational/Taylor residual,continuous contraction and Rayleigh/Temple bounds,plus independent initial-slope RK4 equilibrium control. Model derivation,scalar interval kernel and admitted parent section remain trusted;not full rotor physics or physical validation.')
