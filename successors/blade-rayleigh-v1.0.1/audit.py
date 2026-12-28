"""Independent basis/linear algebra, reconstructed field energy and weak forms."""
from decimal import Decimal as D,localcontext
import engine as e

def gap(a,b):return abs(a-b)/max(D('1e-50'),abs(a),abs(b))
def probe_gap(a,b):
    x=[e.base.decoded(v) for v in a['probes_u']];y=[e.base.decoded(v) for v in b['probes_u']]
    return max(abs(a-b) for a,b in zip(x,y))/max(abs(v) for v in y)

def field(u,n,p,shape,t,variant):
    b=e.base;h=D(1)/n;H=b.shapes(h);q=[D(0)]*4;weak=[b.Z() for _ in u]
    for index,(start,_,coef) in enumerate(b.fe_pieces(u,n)):
        first=[v/h for v in b.derivative(coef)];second=[v/h for v in b.derivative(first)]
        weight=[p['eta']+D('.5')-p['eta']*start-start*start/2,-(p['eta']+start)*h,-h*h/2]
        def normint(a,w):return (h*b.integral(b.product(w,b.product([v.conj() for v in a],a)))).r
        q[0]+=normint(second,[1]);q[1]+=normint(first,weight);q[2]+=normint(coef,[1]);q[3]+=normint(first,[1])
        f=[1] if shape=='uniform' else [2*start,2*h]
        for j,test in enumerate(H):
            dof=2*index+j-2
            if dof<0:continue
            d1=[v/h for v in b.derivative(test)];d2=[v/h for v in b.derivative(d1)]
            kb=h*b.integral(b.product(second,d2));g=h*b.integral(b.product(weight,b.product(first,d1)))
            mass=h*b.integral(b.product(coef,test));s=h*b.integral(b.product(first,d1))
            weak[dof]=weak[dof]+kb+p['kappa']*(g-e.modeflag(variant)*t*s)+b.Z(-p['drive2'],p['gamma'])*(mass+t*s)-p['force_scale']*h*b.integral(b.product(f,test))
    residual=max(abs(v) for v in weak)/max(abs(p['force_scale']*v) for v in b.load(n,shape))
    return q,residual

def check(report,card,protocol,prior,oldroots):
    import study
    checks=0;errors=[];maxima={};rootrefs=[];responses=[];comparisons=[]
    def gate(name,condition,value=None):
        nonlocal checks
        checks+=1
        if not condition:errors.append(name)
        if value is not None:maxima[name.split(':')[0]]=max(maxima.get(name.split(':')[0],D(0)),value)
    expected=study.cases(protocol,prior);rootkeys=[(v,h,n) for v in protocol['root_variants'] for h in protocol['harmonics'] for n in protocol['root_elements']]
    gate('root_coverage',[(r.get('variant'),r.get('harmonic'),r.get('elements')) for r in report['roots']]==rootkeys)
    gate('response_coverage',[r['case'] for r in report['responses']]==expected)
    gate('proof_limits',report['empirical_validation'] is False and report['control_authority']=='none' and report['continuum_count_theorem_transferred'] is False and report['qualified_strength_or_rotor_safety'] is False)
    gate('tau_identity',report['tau_exact']==str(e.tau(card)))
    gate('count_metadata',report['counts']=={'FE_crossing_cases':18,'unit_force_response_cases':72,'FE_forced_solves':216,'derived_force_alternatives':144})
    with localcontext(e.spectral.context()):
        for variant in protocol['root_variants']:
            for h in protocol['harmonics']:
                refs=[e.polynomial_roots(card,h,o,variant,protocol['max_rpm']) for o in protocol['independent_orders']]
                rootrefs.extend(refs);reference=refs[-1]
                for n in protocol['root_elements']:
                    row=next(r for r in report['roots'] if (r['variant'],r['harmonic'],r['elements'])==(variant,h,n))
                    if 'retained_failure' in row:gate('FE_root_failure',False);continue
                    gate('root_count:'+variant+str(h),row['crossings_count_with_multiplicity']==reference['crossings_count_with_multiplicity'])
                    for root,other in zip(row['roots'],reference['roots']):
                        delta=gap(D(root['rpm']),other['rpm']);gate('root_RPM_gap:'+variant+str(h),delta<=D('1e-7'),delta)
                        x=list(map(D,root['vector'][2:]));p=e.modal.parameters(card,protocol['max_rpm']);t=e.dec(e.tau(card));B,G,M,S,MT,GE=e.fe_matrices(p['eta'],t,n,variant)
                        norm=e.modal.dot(x,e.modal.product(MT,x));gate('root_mass_norm',abs(norm-1)<D('1e-35'))
                        k=D(root['kappa']);kb=e.modal.product(B,x);hvec=[h*h*a-b for a,b in zip(e.modal.product(MT,x),e.modal.product(GE,x))]
                        residual=max(abs(a-k*b) for a,b in zip(kb,hvec))/max(D(1),max(abs(v) for v in kb));gate('root_weak_residual',residual<D('1e-25'),residual)
                for a,b in zip(refs[-2]['roots'],reference['roots']):
                    delta=gap(a['rpm'],b['rpm']);gate('root_order18_24',delta<D('1e-12'),delta)
        for index,(row,case) in enumerate(zip(report['responses'],expected)):
            if 'retained_failure' in row:gate('FE_response_failure:'+str(index),False);continue
            try:
                refs={}
                for order in protocol['independent_orders']:
                    refs[str(order)]=e.forced_polynomial(card,case,prior['canonical_zero_spin_lambda'],order)
                    for name in ('scaled_weak_residual','power_relative_gap','real_dynamic_identity_relative_gap'):
                        v=refs[str(order)][name];gate('reference_'+name+':'+str(index),v<=D('1e-35'),v)
                fine=row['meshes']['64'];u=[e.base.decoded(v) for v in fine['vector']];t=e.dec(e.tau(card));p=e.base.physical(card,case['rpm'],case['harmonic'],case['zeta_ref'],prior['canonical_zero_spin_lambda'])
                gate('vector_size',len(u)==128);q,residual=field(u,64,p,case['load_shape'],t,case['variant']);gate('reconstructed_weak',residual<=D('1e-35'),residual)
                qb,qg,qm,qs=q;ge=qg-e.modeflag(case['variant'])*t*qs;mt=qm+t*qs
                for key,value in (('bending',qb),('geometric_unit',ge),('mass',mt)):
                    delta=gap(value,D(fine['forms'][key]));gate('field_form_'+key,delta<D('1e-35'),delta)
                    delta=gap(value,refs['24']['forms'][key]);gate('FE64_reference24_'+key,delta<D('1e-5'),delta)
                for key,value in (('tension_geometric',qg),('translational_mass',qm),('section_slope',qs)):
                    delta=gap(value,D(fine['component_forms'][key]));gate('field_component_'+key,delta<D('1e-35'),delta)
                scale=p['EI']/p['L']/4
                for key,value in (('translational_kinetic',scale*p['drive2']*qm),('rotary_kinetic',scale*p['drive2']*t*qs),('tension_potential',scale*p['kappa']*qg),('section_spin_potential',-e.modeflag(case['variant'])*scale*p['kappa']*t*qs)):
                    delta=gap(value,D(fine['energy_decomposition_J'][key]));gate('field_energy_'+key,delta<D('1e-35'),delta)
                ell=e.base.load(64,case['load_shape']);pin=-2*scale*p['drive_omega']*sum((v.i*p['force_scale']*f for v,f in zip(u,ell)),D(0));pdiss=2*scale*p['drive_omega']*p['gamma']*mt
                for key,value in (('input',pin),('dissipated',pdiss)):
                    delta=gap(value,D(fine['average_power_W'][key]));gate('field_power_'+key,delta<D('1e-35'),delta)
                actual_regime=study.load(study.encoded(e.regimes(card,case['rpm'],e.exact_fe_field(u,64))))
                gate('regime_readback',actual_regime==fine['regime_by_force'])
                for mesh,result in row['meshes'].items():
                    gate('tip_identity',result['tip_u']==result['probes_u'][-1])
                    for metric in ('scaled_weak_residual','power_relative_gap','real_dynamic_identity_relative_gap'):
                        value=D(result[metric]);gate('FE_'+metric,value<D('1e-35'),value)
                for label,a,b,limit in (('FE64_reference24_probes',fine,refs['24'],D('1e-5')),('FE32_FE64_probes',row['meshes']['32'],fine,D('1e-5')),('reference18_24_probes',refs['18'],refs['24'],D('1e-12'))):
                    delta=probe_gap(a,b);gate(label,delta<limit,delta)
                parent=next(v for v in prior['cases'] if v['case']=={k:v for k,v in case.items() if k!='variant'})
                delta=probe_gap(fine,parent['meshes']['64'])
                comparisons.append({'case':case,'complex_probe_change_relative_to_EB':delta,'tip_amplitude_relative_change':abs(e.base.decoded(fine['tip_u']))/abs(e.base.decoded(parent['meshes']['64']['tip_u']))-1,
                                    'same_regime_as_EB':[a['status']==b['status'] for a,b in zip(fine['regime_by_force'],parent['regime_by_force'])]})
                responses.append({'case':case,'orders':refs,'reconstructed_weak_residual':residual})
            except Exception as exc:errors.append(str(index)+': '+type(exc).__name__+': '+str(exc));responses.append({'case':case,'retained_failure':type(exc).__name__+': '+str(exc)})
    return {'status':'PASS' if not errors else 'FAIL','checks':checks,'errors':errors,'maximum_scaled_gaps':maxima,'root_references':rootrefs,'response_references':responses,'matched_EB_comparisons':comparisons,
            'independence':'FE complex banded LDL and exact polynomial real-block elimination; crossing inertia versus complete bending-whitened spectra. FE cubic integral readback reconstructs mass,slope,bending,tension and weak residual. Common frozen physical/complex accounting and rational field-bound helpers are disclosed.',
            'continuum_count_theorem_transferred':False,'continuum_response_error_certified':False,'empirical_validation':False,'control_authority':'none'}
