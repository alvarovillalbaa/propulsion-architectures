"""Independent two-field spectral comparisons and reconstructed FE weak forms."""
from decimal import Decimal as D,localcontext
import engine as e
import independent

def gap(a,b):return abs(a-b)/max(D('1e-50'),abs(a),abs(b))
def probes(a,b,key):
    x=[e.z.decoded(v) for v in a[key]];y=[e.z.decoded(v) for v in b[key]]
    return max(abs(v-w) for v,w in zip(x,y))/max(abs(v) for v in y)
def field_readback(x,n,p,sigma,tau,shape):
    z=e.z;h=D(1)/n;u_test,p_test=e.local_shapes(n);free=[i for i in range(4*n+3) if i not in (0,2)];index={v:i for i,v in enumerate(free)};weak=[z.Z() for _ in x];q={key:D(0) for key in ('bending','shear','tension','translation','rotation')}
    for cell,(u,psi) in enumerate(e.fe_fields(x,n)):
        du=[v/h for v in z.derivative(u)];dp=[v/h for v in z.derivative(psi)];gamma=e.subtract(du,psi);start=D(cell)/n;weight=[p['eta']+D('.5')-p['eta']*start-start*start/2,-(p['eta']+start)*h,-h*h/2]
        for key,a,w in (('bending',dp,[1]),('shear',gamma,[1]),('tension',du,weight),('translation',u,[1]),('rotation',psi,[1])):q[key]+=(h*z.integral(z.product(w,z.product([v.conj() for v in a],a)))).r
        f=[1] if shape=='uniform' else [2*start,2*h]
        for j,(v,theta) in enumerate(zip(u_test,p_test)):
            gi=4*cell+j
            if gi not in index:continue
            dv=[v/h for v in e.derivative(v)];dt=[v/h for v in e.derivative(theta)]
            elastic=sigma*h*z.integral(z.product(gamma,e.subtract(dv,theta)))+h*z.integral(z.product(dp,dt))
            spin=p['kappa']*h*(z.integral(z.product(weight,z.product(du,dv)))-tau*z.integral(z.product(psi,theta)))
            mass=h*(z.integral(z.product(u,v))+tau*z.integral(z.product(psi,theta)))
            weak[index[gi]]=weak[index[gi]]+elastic+spin+z.Z(-p['drive2'],p['gamma'])*mass-p['force_scale']*h*z.integral(z.product(f,v))
    residual=max(abs(v) for v in weak)/max(abs(p['force_scale']*v) for v in e.load(n,shape))
    return q,residual

def check(report,card,protocol,prior):
    import study
    checks=0;errors=[];maxima={};rootrefs=[];response_refs=[];comparisons=[]
    def gate(name,condition,value=None):
        nonlocal checks
        checks+=1
        if not condition:errors.append(name)
        if value is not None:maxima[name.split(':')[0]]=max(maxima.get(name.split(':')[0],D(0)),value)
    expected=study.cases(protocol,prior);keys=[(nu,h,n) for nu in protocol['poisson_ratios'] for h in protocol['harmonics'] for n in protocol['root_elements']]
    gate('root_coverage',[(v.get('nu'),v.get('harmonic'),v.get('elements')) for v in report['roots']]==keys)
    gate('response_coverage',[v['case'] for v in report['responses']]==expected)
    gate('proof_limits',report['empirical_validation'] is False and report['control_authority']=='none' and report['continuum_count_theorem_transferred'] is False and report['qualified_strength_or_rotor_safety'] is False)
    gate('new_properties_authored',report['poisson_ratio_evidence']=='authored_sensitivity' and report['shear_factor']==protocol['shear_factor'])
    with localcontext(e.r.spectral.context()):
        for nu in protocol['poisson_ratios']:
            for h in protocol['harmonics']:
                refs=[independent.roots(card,nu,protocol['shear_factor'],o,h,protocol['max_rpm']) for o in protocol['independent_orders']];rootrefs.extend(refs);fine=refs[-1]
                for n in protocol['root_elements']:
                    row=next(v for v in report['roots'] if (v['nu'],v['harmonic'],v['elements'])==(nu,h,n))
                    if 'retained_failure' in row:gate('root_failure',False);continue
                    gate('root_count',row['crossings_count_with_multiplicity']==fine['crossings_count_with_multiplicity'])
                    for a,b in zip(row['roots'],fine['roots']):
                        delta=gap(D(a['rpm']),b['rpm']);gate('root_RPM_gap',delta<D('1e-7'),delta)
                        gate('root_FE_weak_residual',D(a['normalized_weak_residual'])<D('1e-25'))
                        gate('root_FE_mass_norm',abs(D(a['total_mass_norm'])-1)<D('1e-35'))
                for a,b in zip(refs[-2]['roots'],fine['roots']):
                    delta=gap(a['rpm'],b['rpm']);gate('root_order18_24',delta<D('1e-12'),delta)
        for number,(row,case) in enumerate(zip(report['responses'],expected)):
            if 'retained_failure' in row:gate('response_failure:'+str(number),False);continue
            try:
                refs={}
                for order in protocol['independent_orders']:
                    out=independent.response(card,case,prior['canonical_zero_spin_lambda'],order,protocol['shear_factor']);refs[str(order)]=out
                    for metric in ('scaled_weak_residual','power_relative_gap','real_dynamic_identity_relative_gap'):
                        value=out[metric];gate('reference_'+metric,value<D('1e-35'),value)
                fine=row['meshes']['64'];x=[e.z.decoded(v) for v in fine['vector']];tf,sf=e.parameters(card,case['nu'],protocol['shear_factor']);tau,sigma=e.dec(tf),e.dec(sf);p=e.z.physical(card,case['rpm'],case['harmonic'],case['zeta_ref'],prior['canonical_zero_spin_lambda'])
                gate('vector_size',len(x)==257);q,res=field_readback(x,64,p,sigma,tau,case['load_shape']);gate('field_weak_residual',res<D('1e-35'),res)
                for key,value in q.items():
                    delta=gap(value,D(fine['forms'][key]));gate('field_form_'+key,delta<D('1e-35'),delta)
                    delta=gap(value,refs['24']['forms'][key]);gate('FE64_reference24_'+key,delta<D('1e-4'),delta)
                scale=p['EI']/p['L']/4
                for key,value in (('bending',scale*q['bending']),('shear',scale*sigma*q['shear']),('tension',scale*p['kappa']*q['tension']),('section_spin',-scale*p['kappa']*tau*q['rotation']),('translational_kinetic',scale*p['drive2']*q['translation']),('rotary_kinetic',scale*p['drive2']*tau*q['rotation'])):
                    delta=gap(value,D(fine['average_energy_J'][key]));gate('field_energy_'+key,delta<D('1e-35'),delta)
                mass=q['translation']+tau*q['rotation'];ell=e.load(64,case['load_shape']);pin=-2*scale*p['drive_omega']*sum((v.i*p['force_scale']*f for v,f in zip(x,ell)),D(0));pdiss=2*scale*p['drive_omega']*p['gamma']*mass
                for key,value in (('input',pin),('dissipated',pdiss)):
                    delta=gap(value,D(fine['average_power_W'][key]));gate('field_power_'+key,delta<D('1e-35'),delta)
                gate('regime_readback',fine['regime_by_force']==study.load(study.encoded(e.shear_regimes(card,case['rpm'],e.exact_fields(x,64)))))
                gate('clamp_u_and_rotation',fine['probes_u'][0]==['0','0'] and fine['probes_psi'][0]==['0','0'])
                for result in row['meshes'].values():
                    for metric in ('scaled_weak_residual','power_relative_gap','real_dynamic_identity_relative_gap'):
                        value=D(result[metric]);gate('FE_'+metric,value<D('1e-35'),value)
                for key in ('probes_u','probes_psi'):
                    for label,a,b,limit in (('FE64_reference24',fine,refs['24'],D('1e-5')),('FE32_FE64',row['meshes']['32'],fine,D('1e-5')),('reference18_24',refs['18'],refs['24'],D('1e-12'))):
                        delta=probes(a,b,key);gate(label+'_'+key,delta<limit,delta)
                parent=next(v for v in prior['cases'] if v['case']=={k:v for k,v in case.items() if k!='nu'})
                rayleigh=study.rayleigh_response(case)
                delta=probes(fine,rayleigh,'probes_u')
                comparisons.append({'case':case,'complex_displacement_change_relative_to_Rayleigh':delta,'tip_amplitude_relative_change':abs(e.z.decoded(fine['probes_u'][-1]))/abs(e.z.decoded(rayleigh['probes_u'][-1]))-1,'same_regime_as_Rayleigh':[a['status']==b['status'] for a,b in zip(fine['regime_by_force'],rayleigh['regime_by_force'])]})
                response_refs.append({'case':case,'orders':refs,'reconstructed_weak_residual':res})
            except Exception as exc:errors.append(str(number)+': '+type(exc).__name__+': '+str(exc));response_refs.append({'case':case,'retained_failure':type(exc).__name__+': '+str(exc)})
    return {'status':'PASS' if not errors else 'FAIL','checks':checks,'errors':errors,'maximum_scaled_gaps':maxima,'root_references':rootrefs,'response_references':response_refs,'matched_Rayleigh_comparisons':comparisons,
            'independence':'Compatible piecewise Hermite displacement/P2 rotation and banded LDL versus independent global s*Legendre fields,exact rational forms,dense real-block elimination and complete elastic-whitened spectrum. FE cubic/quadratic fields are reintegrated. Shared frozen physical conversion,complex arithmetic and rational envelope primitives disclosed.',
            'continuum_count_theorem_transferred':False,'continuum_response_error_certified':False,'empirical_validation':False,'control_authority':'none'}
