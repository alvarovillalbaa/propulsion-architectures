"""Source readback, independent quadrature and exact finite-pencil eigen counts."""
from fractions import Fraction as F
import math
import reference as r
from upstream import parameters,I


def check_case(row,card,section,p,parent):
    count=0;errors=[];spaces=[]
    def gate(ok,label):
        nonlocal count
        count+=1
        if not ok:errors.append(label)
    try:
        gate(set(row)=={'nu','rpm','root_pitch_over_pi','parameters','spaces'},'case_shape')
        par=parameters(card,section,row['nu'],row['rpm'],row['root_pitch_over_pi'])
        expected={k:par[k].dump() for k in ['eta','scale','cubic','chi']};expected['d_exact']=str(par['d'])
        gate(row['parameters']==expected,'mass_normalization_and_parameter_readback')
        proof=r.continuum(par,parent,row['root_pitch_over_pi'],card,section,row['nu'])
        gate([v['order_per_field'] for v in row['spaces']]==p['basis_orders'],'nested_space_coverage')
        mid=lambda x:(float(x.lo)+float(x.hi))/2
        field=r.GaussField(parent['source_profile'],mid(par['eta']),float(par['ratio']),float(par['root']),mid(par['cubic']),mid(par['chi']),float(par['d']))
        maximum=p['basis_orders'][-1];independent,independent_scalar=r.independent_matrix(field,maximum,p['reference_Gauss_cells'],True)
        last=row['spaces'][-1];maxmatrix=last['matrix'];coarse=[]
        for rec,m in zip(row['spaces'],p['basis_orders']):
            gate(set(rec)=={'order_per_field','matrix','projected_scalar_QS_matrix','coupled_roots','massless_finite_Schur_lambda1_numerical','projected_scalar_QS_lambda1_numerical'},'space_shape')
            K=rec['matrix'];Q=rec['projected_scalar_QS_matrix'];n=2*m
            gate(len(K)==n and all(len(v)==n for v in K),'matrix_shape')
            gate(len(Q)==m and all(len(v)==m for v in Q),'scalar_projection_shape')
            ids=list(range(m))+list(range(maximum,maximum+m))
            gate(K==[[maxmatrix[i][j] for j in ids] for i in ids],'exact_nested_matrix_projection')
            gate(Q==[v[:m] for v in last['projected_scalar_QS_matrix'][:m]],'exact_nested_scalar_projection')
            gate(all(F(K[i][j])==0 for i in range(m) for j in range(m) if i!=j) and all(F(K[i][i])>0 for i in range(m)),'positive_diagonal_axial_block')
            gate(r.inertia(K,0,[1]*n)==0,'exact_finite_positive_definiteness')
            roots=rec['coupled_roots'];gate(len(roots)==4,'four_eigenvalues')
            certified=[]
            for i,root in enumerate(roots):
                gate(set(root)=={'lambda_numerical','vector','axial_mass_fraction_numerical','matrix_residual_norm'},'eigenpair_shape')
                cert=r.enclose(K,root['lambda_numerical'],i,[1]*n,p['matrix_eigenvalue_relative_radius']);certified.append(cert)
                gate(cert['inertia_at_endpoints']==[i,i+1],'exact_indexed_matrix_root')
                vec=list(map(F,root['vector']));gate(len(vec)==n,'eigenvector_shape')
                norm=sum(x*x for x in vec);gate(abs(norm-1)<=F(p['vector_norm_tolerance']),'vector_normalization')
                lam=F(root['lambda_numerical']);res=sum((sum(F(a)*b for a,b in zip(line,vec))-lam*x)**2 for line,x in zip(K,vec))
                gate(res<=F(p['relative_eigenvector_residual_tolerance'])**2*max(F(1),abs(lam))**2,'exact_vector_residual')
                fraction=sum(x*x for x in vec[:m])/norm
                gate(abs(F(root['axial_mass_fraction_numerical'])-fraction)<=F(p['vector_norm_tolerance']),'axial_mass_participation')
            schur=r.enclose(K,rec['massless_finite_Schur_lambda1_numerical'],0,[0]*m+[1]*m,p['matrix_eigenvalue_relative_radius'])
            gate(schur['inertia_at_endpoints']==[0,1],'exact_massless_Schur_root')
            scalar=r.enclose(Q,rec['projected_scalar_QS_lambda1_numerical'],0,[1]*m,p['matrix_eigenvalue_relative_radius'])
            gate(scalar['inertia_at_endpoints']==[0,1],'exact_projected_scalar_root')
            full=I(*certified[0]['lambda_interval_exact']);massless=I(*schur['lambda_interval_exact']);ratio=(full/massless).sqrt()
            gate(ratio.lo<=1,'paired_order_not_refuted')
            uncoupled=proof['exact_zero_coupling']
            if uncoupled:
                gate(all(F(K[i][m+j])==0 for i in range(m) for j in range(m)),'zero_coupling_matrix_identity')
                gate(min(F(K[i][i]) for i in range(m))>F(schur['lambda_interval_exact'][1]),'zero_coupling_torsion_below_axial')
                status='EXACT_ZERO_COUPLING';interval=['1','1']
            else:
                status='RESOLVED_FINITE_SOFTENING' if ratio.hi<1 else 'NUMERICALLY_UNRESOLVED'
                interval=[str(ratio.lo),str(min(ratio.hi,1))]
            spaces.append({'order_per_field':m,'coupled_eigenvalue_enclosures':certified,'massless_Schur_enclosure':schur,
                           'projected_scalar_QS_enclosure':scalar,'paired_frequency_ratio_interval':interval,'paired_resolution':status})
            coarse.append(F(roots[0]['lambda_numerical']))
        for a,b in zip(coarse,coarse[1:]):gate(b<=a+F(p['nested_Ritz_absolute_tolerance']),'nested_Ritz_first_root')
        matrixgap=max(abs(float(K)-J)/max(1.0,math.sqrt(abs(independent[i][i]*independent[j][j]))) for i,line in enumerate(maxmatrix) for j,(K,J) in enumerate(zip(line,independent[i])))
        gate(matrixgap<=float(p['independent_matrix_scaled_tolerance']),'independent_Gauss_bisection_outer_product_matrix')
        scalargap=max(abs(float(x)-y)/max(1.0,math.sqrt(abs(independent_scalar[i][i]*independent_scalar[j][j]))) for i,line in enumerate(last['projected_scalar_QS_matrix']) for j,(x,y) in enumerate(zip(line,independent_scalar[i])))
        gate(scalargap<=float(p['independent_matrix_scaled_tolerance']),'independent_scalar_operator_matrix')
        return {'checks':count,'errors':errors,'continuum_first_ratio_conditions_verified':not errors,
                'continuum':proof,'spaces':spaces,'maximum_scaled_independent_matrix_gap':format(matrixgap,'.17g'),
                'maximum_scaled_independent_scalar_gap':format(scalargap,'.17g')}
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError,OverflowError) as exc:
        gate(False,'case_refused:'+type(exc).__name__+':'+str(exc))
        return {'checks':count,'errors':errors,'continuum_first_ratio_conditions_verified':False}


def check(report,card,section,p,parents,progress=False):
    checks=0;errors=[];results=[]
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    fields={'version','freeze_sha256','source_contract_sha256','parent_study_sha256','cases','axial_inertia_retained','reference_load_feedback_retained','full_rotor_model','empirical_validation','material_parameters_identified','physical_operating_points_admitted','control_authority','proof_limits'}
    gate(set(report)==fields,'report_shape');gate(report.get('axial_inertia_retained') is True,'axial_inertia_retained')
    for k in ['reference_load_feedback_retained','full_rotor_model','empirical_validation','material_parameters_identified','physical_operating_points_admitted']:gate(report.get(k) is False,'unsupported_claim:'+k)
    gate(report.get('control_authority')=='none' and report.get('proof_limits')==p['limits'],'authority_and_limits')
    expected=[(nu,rpm,pitch) for nu in p['poisson_ratios'] for rpm in p['rotation_RPM'] for pitch in p['root_pitch_over_pi']]
    gate(len(report['cases'])==len(expected),'case_coverage');lookup={(v['nu'],v['rpm'],v['root_pitch_over_pi']):v for v in parents}
    for case,key in zip(report['cases'],expected):
        gate(tuple(case.get(k) for k in ['nu','rpm','root_pitch_over_pi'])==key,'case_identity')
        out=check_case(case,card,section,p,lookup[key]);checks+=out['checks'];errors.extend(out['errors']);results.append(dict(nu=key[0],rpm=key[1],root_pitch_over_pi=key[2],**out))
        if progress:
            import sys
            print(*key,'verified' if not out['errors'] else out['errors'][:2],file=sys.stderr,flush=True)
    return {'status':'PASS' if not errors else 'FAIL','checks':checks,'errors':errors,'reference_cases':results,
            'continuum_first_ratio_cases':sum(v['continuum_first_ratio_conditions_verified'] for v in results),
            'strict_continuum_softening_cases':sum(v.get('continuum',{}).get('strict_softening_proved',False) for v in results),
            'exact_zero_coupling_cases':sum(v.get('continuum',{}).get('exact_zero_coupling',False) for v in results),
            'physical_operating_points_admitted':False,'full_rotor_model':False,'empirical_validation':False,'formal_proof_checker':False,'control_authority':'none',
            'trust_boundary':'Continuum comparison follows a documented positive-operator resolvent bound using inherited static enclosures. Exact integer Bareiss checks only serialized finite matrices;independent Gauss/bisection/outer-product quadrature is numerical. Shared source scalar arithmetic and derivations remain trusted. Finite roots are not continuum point certificates or physical calibration.'}
