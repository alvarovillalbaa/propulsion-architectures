"""Independent geometry/inverse audit; retains every failed gate."""
from fractions import Fraction as F
from itertools import product
import geometry as g
import reference as r


def check(report,card,p,parents):
    checks=0;errors=[];vertices=0;maximum={}
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    def close(a,b,tol,label):
        gap=abs(F(a)-F(b));maximum[label.split(':')[0]]=max(maximum.get(label.split(':')[0],F(0)),gap)
        gate(gap<=F(tol),label)
    def mat(A):return [[F(v) for v in row] for row in A]
    primary,parent_audit=parents
    refs=[r.polynomial_geometry(card,nu,p['shear_factor'],row) for nu in p['poisson_ratios'] for row in parent_audit['reference_sensitivities'] if row['nu']==nu]
    expected={(nu,n,h) for nu in p['poisson_ratios'] for n in p['FE_elements'] for h in p['harmonics']}
    rows=report['FE_geometry'];gate(len(rows)==len(expected) and {(x.get('nu'),x.get('elements'),x.get('harmonic')) for x in rows}==expected,'complete_FE_coverage')
    for row in rows:
        if 'retained_failure' in row:gate(False,'retained_FE_failure');continue
        src=next(x for x in primary['FE_sensitivities'] if (x['nu'],x['elements'],x['harmonic'])==(row['nu'],row['elements'],row['harmonic']))
        fresh=g.fe_geometry(card,row['nu'],p['shear_factor'],src)
        gate(row==fresh,'FE_readback')
        close(row['s_exact'],src['log_sigma_sensitivity_exact'],'1e-70','parent_s_reconstruction')
        v=list(map(F,row['geometry_row_exact']));gate(sum(v)==-1 and v[2]==0,'FE_homogeneity_and_chord')
        if row['elements'] in (64,128):
            ref=next(x for x in refs if (x['nu'],x['order'],x['harmonic'])==(row['nu'],24,row['harmonic']))
            for j in range(4):close(v[j],ref['geometry_row_exact'][j],p['gates']['FE_geometry_absolute_gap'],'FE_reference_geometry')
    section_refs=[r.prandtl_shape(card,n) for n in p['Prandtl_orders']]
    gate([s.get('terms') for s in report['torsion_shape']]==p['Saint_Venant_terms'],'torsion_series_coverage')
    for s in report['torsion_shape']:
        if 'retained_failure' in s:gate(False,'retained_section_failure');continue
        gate(s==g.torsion_shape(card,s['terms']),'torsion_point_readback')
        T=F(s['thickness_log_derivative_exact']);gate(sum(map(F,s['geometry_row_exact']))==-1,'torsion_homogeneity')
        for ref in section_refs:gate(F(ref['thickness_log_derivative_lower_exact'])<=T<=F(ref['thickness_log_derivative_upper_exact']),'Prandtl_derivative_encloses_primary')
    if all('retained_failure' not in s for s in report['torsion_shape']):close(report['torsion_shape'][0]['thickness_log_derivative_exact'],report['torsion_shape'][-1]['thickness_log_derivative_exact'],p['gates']['section_128_256_gap'],'section_refinement')
    gate(len(report['designs'])==6 and {(d.get('nu'),d.get('parent_space')) for d in report['designs']}=={(nu,b) for nu in p['poisson_ratios'] for b in p['source_spaces']},'complete_designs')
    design_refs=[]
    for d in report['designs']:
        if 'retained_failure' in d:gate(False,'retained_design_failure');continue
        model=d['design'];J,H,A=map(mat,(model['material_J_exact'],model['geometry_J_exact'],model['full_J_exact']))
        src=rows if d['parent_space']=='FE128' else refs;size='elements' if d['parent_space']=='FE128' else 'order';n=128 if size=='elements' else 24
        pair=sorted([x for x in src if x['nu']==d['nu'] and x[size]==n],key=lambda x:x['harmonic'])
        expected_J=[[F(1,2)-F(x['s_exact']),F(x['s_exact']),F(x['s_exact'])] for x in pair]+[[F(0),F(1,2),F(0)]]
        gate(J==expected_J,'material_owner_rows')
        gate(H==mat([pair[0]['geometry_row_exact'],pair[1]['geometry_row_exact'],report['torsion_shape'][0]['geometry_row_exact']]),'shared_geometry_owner_rows')
        gate(A==[[j[0],j[1],F(-1,2),j[2],*h] for j,h in zip(J,H)],'full_owner_rows')
        inv=r.inverse(J);gate(inv==mat(model['inverse_exact']),'independent_Gauss_Jordan_inverse')
        gate(model['free_geometry_rank']==3 and model['free_geometry_nullity']==5,'rank_nullity')
        gate(len(model['full_null_vectors_exact'])==5,'five_null_vectors')
        for v in model['full_null_vectors_exact']:gate(all(sum(a*b for a,b in zip(row,map(F,v)))==0 for row in A),'full_geometry_null')
        uniform=[F(2),F(2),F(0),F(0),F(1),F(1),F(1),F(1)]
        gate(all(sum(a*b for a,b in zip(row,uniform))==0 for row in A),'uniform_geometry_material_scale_null')
        boxes=model['error_boxes'];gate(len(boxes)==12,'box_count')
        expected_boxes={(q['name'],str(F(e))) for q in p['geometry_profiles'] for e in p['log_frequency_budgets']}
        gate({(b['profile'],b['log_frequency_budget_exact']) for b in boxes}==expected_boxes,'box_coverage')
        radii_readback=[]
        for box in boxes:
            prof=next(q for q in p['geometry_profiles'] if q['name']==box['profile']);R,limits=g.profile(prof['name'],prof['log_budget'])
            nuisance=[[-v for v in row] for row in g.mm(inv,g.mm(H,R))]
            M=[[*row,*n] for row,n in zip(inv,nuisance)];nu=F(d['nu']);nurow=[(1+nu)*(a-b) for a,b in zip(M[0],M[1])]
            targets=[*M,nurow];budgets=[F(box['log_frequency_budget_exact'])]*3+limits
            gate(mat(box['error_map_exact'])==M and list(map(F,box['nu_error_row_exact']))==nurow,'geometry_chain_rule_map')
            gate(list(map(F,box['input_budgets_exact']))==budgets and F(box['geometry_log_budget_exact'])==F(prof['log_budget']),'registered_input_budgets')
            observed=[F(0)]*4
            for signs in product((-1,1),repeat=len(budgets)):
                x=[v*s for v,s in zip(budgets,signs)];vertices+=1
                for i,row in enumerate(targets):observed[i]=max(observed[i],abs(sum(v*w for v,w in zip(row,x))))
            gate(box['vertices_to_audit']==2**len(budgets),'vertex_count')
            for x,y in zip(observed,map(F,box['target_radii_exact'])):gate(x==y,'enumerated_exact_radius')
            gate(len(box['attaining_witnesses'])==8,'attaining_witness_count')
            for w in box['attaining_witnesses']:
                x=list(map(F,w['input_exact']));i=w['target'];gate(len(x)==len(budgets) and all(abs(v)<=lim for v,lim in zip(x,budgets)),'witness_admitted')
                gate(sum(v*z for v,z in zip(targets[i],x))==F(w['target_error_exact'])==w['sign']*observed[i],'witness_attains')
            if prof['name']=='common_scale':gate(nurow[-1]==0 and all(M[i][-1]==(2 if i<2 else 0) for i in range(3)),'common_scale_nu_cancellation')
            radii_readback.append(dict(profile=prof['name'],log_frequency_budget_exact=box['log_frequency_budget_exact'],target_radii_exact=list(map(str,observed))))
        design_refs.append(dict(nu=d['nu'],parent_space=d['parent_space'],boxes=radii_readback))
    controls=r.finite_controls(card,p,refs)
    for control in controls:close(control['Richardson_derivative'],control['baseline_derivative_exact'],p['gates']['Richardson_geometry_gap'],'geometry_Richardson')
    gate(vertices==5040,'all_registered_vertices')
    for k in ['empirical_validation','physical_confidence_intervals','material_parameters_identified','coupled_spinning_torsion_model']:gate(report[k] is False,'unsupported_claim:'+k)
    gate(report['control_authority']=='none','no_operating_authority')
    return dict(status='PASS' if not errors else 'RETAINED_FAILURE',checks=checks,errors=errors,reference_geometry=refs,Prandtl_derivative_enclosures=section_refs,
                design_references=design_refs,geometry_finite_difference_controls=controls,new_control_spectra=sum(c['new_spectra'] for c in controls),
                exact_vertices_enumerated=vertices,maximum_absolute_gaps_exact={k:str(v) for k,v in maximum.items()},
                independence='Exact polynomial-integral readback differs from banded FE forms;positive Prandtl derivative bounds differ from tanh derivative;Gauss-Jordan and full vertex enumeration differ from closed inverse and extremizing witnesses.Shared parent forward solvers and explicit source reuse are disclosed.')
