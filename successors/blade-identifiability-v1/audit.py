"""Independent spectra/finite differences and exact serialized inverse algebra."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import identify
import reference
import study


def check(report,card,protocol,parent,parent_audit):
    with localcontext(reference.old.context()):
        checks=0;errors=[];maxima={};refs=[];refpairs=[];differences=[];exact_vertices=0
        def require(ok,code):
            nonlocal checks
            checks+=1
            if not ok:errors.append(code)
        def close(a,b,key,tol=D('1e-40')):
            a,b=D(a),D(b);gap=abs(a-b)/max(D(1),abs(b));maxima[key]=max(maxima.get(key,D(0)),gap)
            require(a.is_finite() and b.is_finite() and gap<=tol,key)
        def exact_pair(pair,s2,s3,nu):
            nonlocal exact_vertices
            a,b=F(s2),F(s3);delta=b-a
            require(delta!=0,'nonzero_group_determinant')
            J=[list(map(F,row)) for row in pair['group_jacobian_exact']]
            V=[list(map(F,row)) for row in pair['inverse_group_jacobian_exact']]
            A=[list(map(F,row)) for row in pair['full_jacobian_exact']]
            require(J==[[F(1,2),a],[F(1,2),b]],'exact_group_jacobian')
            require(A==[[F(1,2)-s,s,F(-1,2),s] for s in [a,b]],'exact_full_jacobian')
            require(pair['structural_null_vectors_exact']==[['1','1','1','0'],['0','1','0','-1']],'exact_null_vector_identity')
            for row in A:
                for vector in pair['structural_null_vectors_exact']:
                    require(sum(x*y for x,y in zip(row,map(F,vector)))==0,'exact_structural_null')
            for i in range(2):
                for j in range(2):require(sum(J[i][k]*V[k][j] for k in range(2))==int(i==j),'exact_inverse_identity')
            require(pair['local_group_rank']==2,'local_group_rank')
            require(len(pair['authored_error_boxes'])==3,'error_budget_coverage')
            for budget,epsilon in zip(pair['authored_error_boxes'],protocol['authored_log_RPM_error_budgets']):
                epsilon=F(epsilon);require(F(budget['log_RPM_error_bound_exact'])==epsilon,'error_budget_identity')
                vertices=[]
                require(len(budget['corners'])==4,'error_box_corner_coverage')
                for corner,sign in zip(budget['corners'],[(-1,-1),(-1,1),(1,-1),(1,1)]):
                    observation=list(map(F,corner['observed_log_RPM_error_exact']));group=list(map(F,corner['group_log_error_exact']))
                    require(observation==[epsilon*sign[0],epsilon*sign[1]],'exact_corner_observation')
                    require([sum(x*y for x,y in zip(row,group)) for row in J]==observation,'exact_corner_pushforward')
                    vertices.append(group);exact_vertices+=1
                radii=list(map(F,budget['group_log_error_radius_exact']))
                for i in range(2):
                    require(radii[i]==epsilon*sum(map(abs,V[i])),'exact_error_radius')
                    require(radii[i]==max(abs(v[i]) for v in vertices),'exact_attained_error_radius')
                require(F(budget['conditional_nu_linear_error_radius_exact'])==(1+F(nu))*radii[1],'conditional_nu_radius')
            require(F(pair['equal_log_RPM_budget_for_conditional_nu_error_0_01_exact'])==F('.01')*abs(delta)/(2*(1+F(nu))),'conditional_nu_budget')
            trace=D('.5')+identify.dec(a*a+b*b);det=identify.dec(delta/2)
            condition=(trace+(trace*trace-4*det*det).sqrt())/(2*abs(det))
            close(pair['two_norm_condition_number'],condition,'condition_number')
        for key in ['material_parameters_identified','empirical_validation','physical_confidence_intervals','continuum_sensitivity_error_certified']:
            require(report.get(key) is False,'proof_limits')
        require(report.get('structural_scale_ambiguity_proved_for_model') is True and report.get('shear_factor_modulus_ambiguity_proved_for_model') is True,'structural_scope')
        require(report.get('control_authority')=='none' and report.get('proof_limits')==protocol['limits'],'proof_limits')
        expected=[(nu,n,h) for nu in protocol['poisson_ratios'] for n in protocol['FE_elements'] for h in protocol['harmonics']]
        require(len(report['FE_sensitivities'])==len(expected)==18,'FE_coverage')
        primary={}
        for row,(nu,n,h) in zip(report['FE_sensitivities'],expected):
            try:
                require((row['nu'],row['elements'],row['harmonic'])==(nu,n,h),'FE_case_identity')
                require('retained_failure' not in row,'retained_FE_failure')
                eta,_,scale=reference.old.physical(card,'3000');tau,sigma=identify.e.parameters(card,nu,protocol['shear_factor'])
                K,M,G,forms,_=identify.e.fe_matrices(identify.dec(eta),identify.dec(tau),identify.dec(sigma),n)
                H=[{j:h*h*M[i][j]-G[i][j] for j in r} for i,r in enumerate(K)]
                x=list(map(D,row['vector']));require(len(x)==4*n+1,'FE_vector_size')
                kv,hv=identify.e.mv(K,x),identify.e.mv(H,x)
                elastic=identify.e.dot(x,kv);kappa=elastic/identify.e.dot(x,hv)
                shear=identify.dec(sigma)*identify.e.dot(x,identify.e.mv(forms['shear'],x))
                bending=identify.e.dot(x,identify.e.mv(forms['bending'],x));sensitivity=shear/(2*elastic)
                residual=max(abs(a-kappa*b) for a,b in zip(kv,hv))/max(D(1),max(map(abs,kv)))
                require(residual<=D('1e-40'),'FE_saved_vector_residual')
                close(row['kappa'],kappa,'FE_quotient');close(kappa,D(study.parent_case(parent,nu,n,h)['roots'][0]['kappa']),'parent_kappa',D('1e-24'))
                close(row['elastic_form'],elastic,'FE_elastic_form');close(row['weighted_shear_form'],shear,'FE_shear_form');close(row['bending_form'],bending,'FE_bending_form')
                close(elastic,bending+shear,'elastic_energy_partition')
                close(row['log_sigma_sensitivity'],sensitivity,'FE_energy_derivative')
                close(identify.dec(F(row['log_sigma_sensitivity_exact'])),sensitivity,'FE_exact_derivative',D('1e-70'))
                close(row['rpm'],60*(kappa*identify.dec(scale)).sqrt()/(2*identify.dec(reference.old.PI)),'FE_RPM')
                primary[nu,n,h]=row
            except Exception as exc:require(False,'FE_failure:'+str((nu,n,h))+':'+type(exc).__name__+':'+str(exc))
        for nu in protocol['poisson_ratios']:
            for order in protocol['reference_orders']:
                group=[]
                for h in protocol['harmonics']:
                    try:
                        r=reference.spectrum(card,nu,protocol['shear_factor'],order,h)
                        require(r['weak_residual']<=D('1e-45'),'reference_weak_residual')
                        old=next(v for v in parent_audit['root_references'] if (v['nu'],v['order'],v['harmonic'])==(nu,order,h))
                        close(r['kappa'],D(old['roots'][0]['kappa']),'parent_reference_kappa',D('1e-24'))
                        require(r['all_mu_descending'][0]>max(D(0),r['all_mu_descending'][1]),'simple_reference_branch')
                        refs.append(r);group.append(r)
                    except Exception as exc:require(False,'reference_failure:'+str((nu,order,h))+':'+type(exc).__name__+':'+str(exc))
                if len(group)==2:
                    inverse=identify.pair(*(r['log_sigma_sensitivity_exact'] for r in group),nu,protocol['authored_log_RPM_error_budgets'])
                    exact_pair(inverse,group[0]['log_sigma_sensitivity_exact'],group[1]['log_sigma_sensitivity_exact'],nu)
                    refpairs.append({'nu':nu,'order':order,'inverse':inverse})
        require(len(refs)==18 and len(refpairs)==9,'reference_coverage')
        reference_by={(r['nu'],r['order'],r['harmonic']):r for r in refs}
        for nu in protocol['poisson_ratios']:
            for h in protocol['harmonics']:
                for n,tol in [(64,D('1e-9')),(128,D('1e-10'))]:
                    if (nu,n,h) in primary and (nu,24,h) in reference_by:
                        close(primary[nu,n,h]['log_sigma_sensitivity'],reference_by[nu,24,h]['log_sigma_sensitivity'],'FE'+str(n)+'_reference24_derivative',tol)
                if (nu,18,h) in reference_by and (nu,24,h) in reference_by:
                    close(reference_by[nu,18,h]['log_sigma_sensitivity'],reference_by[nu,24,h]['log_sigma_sensitivity'],'reference18_24_derivative',D('1e-12'))
        require(len(report['FE_inverse_pairs'])==9,'inverse_pair_coverage')
        expected_pairs=[(nu,n) for nu in protocol['poisson_ratios'] for n in protocol['FE_elements']]
        for row,(nu,n) in zip(report['FE_inverse_pairs'],expected_pairs):
            try:
                require((row['nu'],row['elements'])==(nu,n),'inverse_pair_identity')
                exact_pair(row['inverse'],primary[nu,n,2]['log_sigma_sensitivity_exact'],primary[nu,n,3]['log_sigma_sensitivity_exact'],nu)
                if n==128:
                    other=next(r for r in refpairs if r['nu']==nu and r['order']==24)
                    close(row['inverse']['two_norm_condition_number'],other['inverse']['two_norm_condition_number'],'fine_pair_condition',D('1e-4'))
            except Exception as exc:require(False,'inverse_pair_failure:'+str((nu,n))+':'+type(exc).__name__+':'+str(exc))
        for h in protocol['harmonics']:
            try:
                fd=reference.finite_differences(card,'1/3',protocol['shear_factor'],24,h,protocol['finite_difference_log_sigma_steps'])
                close(fd['Richardson_derivative'],reference_by['1/3',24,h]['log_sigma_sensitivity'],'Richardson_derivative',D('1e-13'))
                differences.append({'harmonic':h,**fd})
            except Exception as exc:require(False,'finite_difference_failure:'+str(h)+':'+type(exc).__name__+':'+str(exc))
        controls=report['structural_controls'];require(len(controls['scaling_controls'])==12,'similarity_coverage')
        expected_names=['common-half','common-double','stiffness-four','density-four']
        for row,(nu,name) in zip(controls['scaling_controls'],[(nu,name) for nu in protocol['poisson_ratios'] for name in expected_names]):
            require(row['nu']==nu and row['name']==name,'similarity_identity')
            require(row['eta_tau_sigma_invariant'] is True,'similarity_parameters')
            require(F(row['scale_squared_ratio_exact'])==F(row['E_and_G_multiplier_exact'])/F(row['rho_multiplier_exact']),'similarity_scale')
            require(F(row['RPM_ratio_exact'])**2==F(row['scale_squared_ratio_exact']),'similarity_RPM')
        c=controls['reciprocal_shear_factor_control']
        require(c['identical'] is True and c['left_tau_sigma_exact']==c['right_tau_sigma_exact'],'exact_shear_factor_ambiguity')
        return {'status':'PASS' if not errors else 'FAIL','checks':checks,'errors':errors,'maximum_scaled_gaps':maxima,
                'reference_sensitivities':refs,'reference_inverse_pairs':refpairs,'finite_differences':differences,
                'exact_linearized_box_vertices_checked':exact_vertices,'material_parameters_identified':False,
                'empirical_validation':False,'physical_confidence_intervals':False,'control_authority':'none',
                'independence':'Global rational polynomial forms and full dense spectra versus inherited banded FE modes;independent finite-difference log-frequency derivatives.Exact algebra checks saved numerical Jacobians,not physical uncertainty.'}
