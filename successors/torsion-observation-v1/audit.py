"""Prandtl section bounds and exact augmented-observation readback."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from itertools import product
import observe
import reference
import study


def check(report,card,p,parent,parent_audit):
    with localcontext(observe.parent.e.r.spectral.context()):
        count=0;errors=[];references=[];design_refs=[];vertices=0;maxima={}
        def require(ok,code):
            nonlocal count
            count+=1
            if not ok:errors.append(code)
        def close(a,b,key,tol=D('1e-35')):
            a,b=D(a),D(b);gap=abs(a-b)/max(D(1),abs(b));maxima[key]=max(maxima.get(key,D(0)),gap)
            require(a.is_finite() and b.is_finite() and gap<=tol,key)
        for key in ['common_absolute_scale_identified','material_parameters_identified','empirical_validation','physical_confidence_intervals','coupled_spinning_torsion_model']:
            require(report.get(key) is False,'proof_limits')
        require(report.get('free_logQ_geometry_ambiguity_retained') is True and report.get('known_Q_group_rank')==3,'rank_and_geometry_scope')
        require(report.get('control_authority')=='none' and report.get('proof_limits')==p['limits'],'proof_limits')
        require(report['pi_certificate']==observe.pi_certificate(),'pi_certificate')
        sections=report['sections'];require(len(sections)==3,'primary_section_coverage')
        c,t,L,Ip=observe.geometry(card)
        bounds=[]
        for row,n in zip(sections,p['Saint_Venant_series_terms']):
            try:
                require(row['terms']==n and 'retained_failure' not in row,'primary_section_identity')
                lo,hi=F(row['J_lower_exact']),F(row['J_upper_exact'])
                require(0<lo<hi<c*t**3/3,'positive_section_bounds')
                require(F(row['Ip_exact'])==Ip and F(row['Q_lower_exact'])==lo/(Ip*L*L) and F(row['Q_upper_exact'])==hi/(Ip*L*L),'exact_section_factor')
                require(F(row['positive_series_tail_upper_exact'])==F(1,(2*n+1)**5)+F(1,8*(2*n+1)**4),'primary_tail_bound')
                if bounds:require(lo>=bounds[-1][0] and hi<=bounds[-1][1],'primary_nested_bounds')
                bounds.append((lo,hi))
            except Exception as exc:require(False,'primary_section_failure:'+str(n)+':'+str(exc))
        if len(bounds)==3:require((bounds[-1][1]-bounds[-1][0])/bounds[-1][0]<=F('1e-10'),'primary_fine_width')
        for order in p['Prandtl_Fourier_orders']:
            r=reference.section(card,order);lo,hi=F(r['J_lower_exact']),F(r['J_upper_exact'])
            require(0<lo<hi,'positive_Prandtl_bounds')
            if references:
                require(lo>=F(references[-1]['J_lower_exact']) and hi<=F(references[-1]['J_upper_exact']),'Prandtl_nested_bounds')
            for a,b in bounds:require(max(a,lo)<=min(b,hi),'section_route_intersection')
            references.append(r)
        require((F(references[-1]['J_upper_exact'])-F(references[-1]['J_lower_exact']))/F(references[-1]['J_lower_exact'])<=F('2e-6'),'Prandtl_fine_width')
        require(len(report['torsional_predictions'])==9,'torsion_prediction_coverage')
        expected=[(nu,n) for nu in p['poisson_ratios'] for n in p['Saint_Venant_series_terms']]
        for row,(nu,n) in zip(report['torsional_predictions'],expected):
            try:
                require((row['nu'],row['terms'])==(nu,n),'torsion_prediction_identity')
                out=row['prediction'];lo,hi=F(out['frequency_lower_exact']),F(out['frequency_upper_exact'])
                ratio=F(card['material']['youngs_modulus_Pa'])/(2*(1+F(nu))*F(card['material']['density_kg_m3']))
                require(F(out['G_over_rho_exact'])==ratio and F(out['nu'])==F(nu),'torsion_material_ratio')
                section=next(v for v in sections if v['terms']==n)
                require(0<lo<hi,'positive_frequency_bounds')
                require(lo*lo*16*L*L<=ratio*F(section['J_lower_exact'])/Ip,'exact_frequency_lower')
                require(hi*hi*16*L*L>=ratio*F(section['J_upper_exact'])/Ip,'exact_frequency_upper')
                require(lo<=F(out['frequency_Hz'])<=hi,'frequency_point_inside_enclosure')
            except Exception as exc:require(False,'torsion_prediction_failure:'+str((nu,n))+':'+str(exc))
        expected=[(nu,basis) for nu in p['poisson_ratios'] for basis in p['source_sensitivity_spaces']]
        require(len(report['augmented_designs'])==len(expected)==6,'design_coverage')
        for row,(nu,basis) in zip(report['augmented_designs'],expected):
            try:
                require((row['nu'],row['parent_space'])==(nu,basis),'design_identity')
                oldrows,oldpair=study.source_pair(parent,parent_audit,nu,basis)
                sensitivities=[r['log_sigma_sensitivity_exact'] for r in oldrows]
                require(row['parent_sensitivities_exact']==sensitivities,'parent_derivative_identity')
                a,b=map(F,sensitivities);d=row['design']
                J=[list(map(F,v)) for v in d['J_exact']]
                require(J==[[F(1,2)-s,s,s] for s in [a,b]]+[[F(0),F(1,2),F(0)]],'exact_augmented_jacobian')
                inverse=reference.inverse(J);require(inverse==[list(map(F,r)) for r in d['inverse_exact']],'independent_exact_inverse')
                full=[list(map(F,r)) for r in d['full_material_J_exact']];extended=[list(map(F,r)) for r in d['extended_material_logQ_J_exact']]
                require(full==[[F(1,2)-s,s,F(-1,2),s] for s in [a,b]]+[[F(0),F(1,2),F(-1,2),F(0)]],'full_material_jacobian')
                require(extended==[[*r,F(0) if i<2 else F(1,2)] for i,r in enumerate(full)],'extended_geometry_jacobian')
                require(d['remaining_common_scale_null_exact']==['1','1','1','0'] and d['free_logQ_additional_null_exact']==['0','1','0','-1','-1'],'structural_null_identity')
                for r in full:require(sum(v*w for v,w in zip(r,map(F,d['remaining_common_scale_null_exact'])))==0,'common_scale_null')
                for r in extended:require(sum(v*w for v,w in zip(r,map(F,d['free_logQ_additional_null_exact'])))==0,'free_geometry_null')
                require(sum(v*w for v,w in zip(full[2],[0,1,0,-1]))!=0,'old_shear_factor_null_broken_with_known_geometry')
                M=[list(map(F,r)) for r in d['error_map_with_logQ_exact']]
                require(M==[[*r,v] for r,v in zip(inverse,[0,-1,1])],'geometry_error_map')
                nr=[(1+F(nu))*(M[0][i]-M[1][i]) for i in range(4)]
                require(nr==list(map(F,d['conditional_nu_error_row_exact'])),'conditional_nu_row')
                require(d['known_Q_group_rank']==3,'known_geometry_rank')
                cond=reference.condition(J);close(d['two_norm_condition_number'],cond['condition_number'],'independent_Gram_condition')
                require(len(d['error_boxes'])==9,'error_box_coverage')
                summaries=[]
                for box,(epsilon,gamma) in zip(d['error_boxes'],[(F(e),F(g)) for e in p['authored_log_frequency_budgets'] for g in p['authored_log_Q_budgets']]):
                    require(F(box['log_frequency_budget_exact'])==epsilon and F(box['log_Q_budget_exact'])==gamma,'box_budget_identity')
                    limits=[epsilon]*3+[gamma];dimension=3 if gamma==0 else 4
                    require(len(box['corners'])==2**dimension,'box_corner_coverage')
                    actual=[];nu_actual=[]
                    for corner,signs in zip(box['corners'],product([-1,1],repeat=dimension)):
                        error=list(map(F,corner['input_error_exact']));group=list(map(F,corner['group_error_exact']))
                        require(error==[limits[i]*signs[i] if i<dimension else F(0) for i in range(4)],'exact_input_corner')
                        require([sum(v*w for v,w in zip(r,group))+(error[3]/2 if i==2 else 0) for i,r in enumerate(J)]==error[:3],'exact_forward_error_identity')
                        require(F(corner['conditional_nu_linear_error_exact'])==(1+F(nu))*(group[0]-group[1]),'exact_nu_corner')
                        actual.append(group);nu_actual.append(F(corner['conditional_nu_linear_error_exact']));vertices+=1
                    radii=list(map(F,box['group_error_radii_exact']));nu_radius=F(box['conditional_nu_linear_radius_exact'])
                    for i in range(3):
                        require(radii[i]==sum(abs(v)*w for v,w in zip(M[i],limits)),'exact_group_radius')
                        require(radii[i]==max(abs(x[i]) for x in actual),'exact_attained_group_radius')
                    require(nu_radius==sum(abs(v)*w for v,w in zip(nr,limits))==max(map(abs,nu_actual)),'exact_attained_nu_radius')
                    oldbudget=next(x for x in oldpair['inverse']['authored_error_boxes'] if F(x['log_RPM_error_bound_exact'])==epsilon)
                    gain=F(oldbudget['conditional_nu_linear_error_radius_exact'])/nu_radius
                    summaries.append({'epsilon_exact':str(epsilon),'log_Q_budget_exact':str(gamma),'nu_radius_exact':str(nu_radius),
                                      'old_conditional_nu_radius_exact':oldbudget['conditional_nu_linear_error_radius_exact'],
                                      'old_over_augmented_radius_exact':str(gain),'kappa_s_radius_exact':str(radii[2])})
                if basis=='polynomial24' and nu=='1/3':
                    for i,h in enumerate([2,3]):
                        fd=next(v for v in parent_audit['finite_differences'] if v['harmonic']==h)
                        s=D(fd['Richardson_derivative']);close(observe.dec(J[i][0]),D('.5')-s,'parent_Richardson_group_a',D('1e-13'))
                        close(observe.dec(J[i][1]),s,'parent_Richardson_group_c',D('1e-13'));close(observe.dec(J[i][2]),s,'parent_Richardson_group_k',D('1e-13'))
                design_refs.append({'nu':nu,'parent_space':basis,'independent_Gram':cond,'boxes':summaries})
            except Exception as exc:require(False,'design_failure:'+str((nu,basis))+':'+type(exc).__name__+':'+str(exc))
        require(vertices==720,'complete_exact_vertex_count')
        return {'status':'PASS' if not errors else 'FAIL','checks':count,'errors':errors,'maximum_scaled_gaps':maxima,
                'Prandtl_sections':references,'design_references':design_refs,'exact_vertices_checked':vertices,
                'material_parameters_identified':False,'empirical_validation':False,'physical_confidence_intervals':False,
                'coupled_spinning_torsion_model':False,'control_authority':'none',
                'independence':'Positive Prandtl double Fourier section versus tanh series;shared pi proof/directed primitives disclosed.Exact Gauss-Jordan and cubic Gram-root isolation versus closed inverse/Jacobi.Exposed parent shifted spectra reused as controls.'}
