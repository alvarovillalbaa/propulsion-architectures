"""Independent critical-speed spectrum and variational FE-field reconstruction."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import reference_solver


def mul(a,b):
    out=[D(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out


def integ(p):return sum((v/D(i+1) for i,v in enumerate(p)),D(0))
def diff(p):return [i*p[i] for i in range(1,len(p))] or [D(0)]


def reconstruct(vector,elements,eta,kappa,harmonic):
    step=D(1)/elements;mass=bend=geo=u=t=D(0);ka=[D(0)]*len(vector);ba=[D(0)]*len(vector)
    H=[[D(1),D(0),D(-3),D(2)],[D(0),step,-2*step,step],
       [D(0),D(0),D(3),D(-2)],[D(0),D(0),-step,step]]
    for e in range(elements):
        a,b,c,d=vector[2*e:2*e+4]
        p=[a,step*b,-3*a-2*step*b+3*c-step*d,2*a+step*b-2*c+step*d]
        p1=[v/step for v in diff(p)];p2=[v/step for v in diff(p1)];s=D(e)/elements
        q=[(1-s)*(2*eta+1+s)/2,-(eta+s)*step,-step*step/2]
        mass+=step*integ(mul(p,p));bend+=step*integ(mul(p2,p2));geo+=step*integ(mul(q,mul(p1,p1)))
        u+=step*integ(p);t+=step*integ(mul([2*s,2*step],p))
        for i,shape in enumerate(H):
            h1=[v/step for v in diff(shape)];h2=[v/step for v in diff(h1)]
            ka[2*e+i]+=step*integ(mul(p2,h2))
            ba[2*e+i]+=step*(D(harmonic*harmonic)*integ(mul(p,shape))-integ(mul(q,mul(p1,h1))))
    residual=max(abs(x-kappa*y) for x,y in zip(ka[2:],ba[2:]))/max(D(1),max(abs(x) for x in ka[2:]),max(abs(kappa*x) for x in ba[2:]))
    return {'mass_norm':mass,'bending_form':bend,'geometric_form_unit_kappa':geo,'uniform_load_overlap':u,
            'outward_triangular_load_overlap':t,'normalized_weak_residual':residual}


def check(report,card,protocol,previous):
    old=reference_solver.parent()
    with localcontext(old.context()):
        if report['empirical_validation'] is not False or report['control_authority']!='none' or report['continuum_completeness_certified'] is not False:
            raise ValueError('evidence or authority differs')
        expected_order=[(h,n) for h in protocol['harmonics'] for n in protocol['elements']]
        if report['scheduled_FE_cases']!=9 or [(x['harmonic'],x['elements']) for x in report['cases']]!=expected_order:
            raise ValueError('complete nine-case harmonic/mesh schedule required')
        if report['units']!={'speed':'RPM','frequency':'Hz','kappa':'dimensionless','shape':'dimensionless arbitrary amplitude'}:
            raise ValueError('units differ')
        if report['max_rpm']!=protocol['max_rpm'] or report['physical_feasibility']!='not_established':
            raise ValueError('range or physical feasibility differs')
        eta,cap,scale2=old.physical(card,protocol['max_rpm']);de,dc=old.dec(eta),old.dec(cap);pi=old.dec(old.PI)
        checks=0;errors=[];maxima={};references=[];latest={}
        def near(label,a,b,tolerance='1e-35'):
            nonlocal checks
            checks+=1;a,b=D(a),D(b);gap=abs(a-b)/max(D(1),abs(a),abs(b));key=label.split('/')[-1];maxima[key]=max(maxima.get(key,D(0)),gap)
            if not a.is_finite() or gap>D(tolerance):errors.append(label)
        for h in protocol['harmonics']:
            prior=None
            for order in protocol['independent_orders']:
                ref=reference_solver.spectrum(eta,cap,order,h,scale2)
                if prior:
                    if len(ref['roots'])!=len(prior['roots']):errors.append(str(h)+'/polynomial_count_refinement')
                    for a,b in zip(prior['roots'],ref['roots']):
                        if b['kappa']>a['kappa']+D('1e-32')*max(1,abs(a['kappa'])):errors.append(str(h)+'/polynomial_nested_direction')
                        if order==protocol['independent_orders'][-1]:
                            near(str(h)+'/spectral_refinement_rpm',a['rpm'],b['rpm'],protocol['spectral_refinement_relative_rpm'])
                            for x,y in zip(a['quarter_span_shape'],b['quarter_span_shape']):near(str(h)+'/spectral_refinement_shape',x,y,protocol['spectral_refinement_scaled_shape'])
                references.append(ref);prior=ref
            latest[h]=prior
        previous_mesh={};counts={}
        for case in report['cases']:
            h,n=case['harmonic'],case['elements'];label=str(h)+'P/'+str(n)
            if 'retained_failure' in case:errors.append(label+'/retained_failure');continue
            if case['empirical_validation'] is not False or case['control_authority']!='none' or case['free_DOF']!=2*n:
                raise ValueError('case metadata differs')
            near(label+'/eta',case['eta'],de);near(label+'/kappa_cap',case['kappa_cap'],dc)
            count=case['crossings_count_with_multiplicity'];counts[label]=count
            if type(count) is not int or count<0 or count!=case['inertia_at_cap'] or case['inertia_at_zero']!=0 or len(case['roots'])!=count:
                raise ValueError('crossing denominator/inertia differs')
            if [x['rank'] for x in case['roots']]!=list(range(1,count+1)):raise ValueError('root indexing differs')
            if n==protocol['elements'][-1] and count!=latest[h]['crossings_count_with_multiplicity']:
                errors.append(label+'/independent_complete_range_count')
            for root in case['roots']:
                rank=root['rank'];kappa=D(root['kappa']);v=[D(x) for x in root['vector']]
                if len(v)!=2*(n+1) or v[:2]!=[0,0] or v[-2]<=0:raise ValueError('clamp/phase/dimension differs')
                lo,hi=map(D,root['kappa_bracket'])
                if not 0<lo<=kappa<=hi<dc or hi-lo>D('1.01e-26')*max(1,kappa) or root['inertia_at_bracket']!=[rank-1,rank]:
                    raise ValueError('indexed simple-root bracket differs')
                values=reconstruct(v,n,de,kappa,h)
                for k,e in values.items():near(label+'/'+str(rank)+'/'+k,root[k],e)
                near(label+'/unit_mass',values['mass_norm'],1)
                near(label+'/critical_Rayleigh',kappa,values['bending_form']/(h*h*values['mass_norm']-values['geometric_form_unit_kappa']))
                if values['normalized_weak_residual']>D('1e-25') or D(root['normalized_weak_residual'])>D('1e-25'):errors.append(label+'/critical_weak_residual')
                for key,flag,bound in [('uniform_load_overlap','uniform_overlap_numerically_nonzero',D(1)),('outward_triangular_load_overlap','triangular_overlap_numerically_nonzero',D(4)/3)]:
                    if root[flag] is not (abs(values[key])>D('1e-12')) or values[key]**2>bound+D('1e-35'):
                        raise ValueError('load overlap metadata/Cauchy bound differs')
                rpm=60*(kappa*old.dec(scale2)).sqrt()/(2*pi)
                near(label+'/rpm',root['rpm'],rpm);near(label+'/frequency_Hz',root['frequency_Hz'],D(h)*rpm/60)
                matched=next((x['rpm_interval'] for x in previous['harmonic_crossing_intervals'] if x['harmonic']==h and x['rank']==rank and D(x['rpm_interval'][0])<=rpm<=D(x['rpm_interval'][1])),None)
                if root['previous_grid_interval']!=matched:raise ValueError('previous-grid association differs')
                if len(root['rpm_bracket'])!=2 or len(root['quarter_span_shape'])!=5:raise ValueError('complete probes/brackets required')
                for a,k in zip(root['rpm_bracket'],(lo,hi)):near(label+'/rpm_bracket',a,60*(k*old.dec(scale2)).sqrt()/(2*pi))
                for a,b in zip(root['quarter_span_shape'],[v[2*(i*n//4)] for i in range(5)]):near(label+'/probe_coherence',a,b)
                prior=previous_mesh.get((h,rank))
                if prior is not None and kappa>prior+D('1e-24')*max(1,prior):errors.append(label+'/nested_FE_direction')
                previous_mesh[h,rank]=kappa
                if n==protocol['elements'][-1] and rank<=len(latest[h]['roots']):
                    ref=latest[h]['roots'][rank-1]
                    near(label+'/FE_reference_rpm',rpm,ref['rpm'],protocol['finest_mesh_relative_rpm'])
                    for a,b in zip(root['quarter_span_shape'],ref['quarter_span_shape']):near(label+'/FE_reference_shape',a,b,protocol['finest_mesh_scaled_shape'])
                    for k in ('uniform_load_overlap','outward_triangular_load_overlap'):near(label+'/FE_reference_'+k,root[k],ref[k],protocol['finest_mesh_scaled_shape'])
        return {'status':'PASS' if not errors else 'RETAINED_DENIALS','checks':checks,'errors':errors,'references':references,
                'FE_crossing_counts':counts,'independent_matrix_spectra':len(references),
                'maximum_scaled_gaps':{k:('0' if v==0 else format(v,'.50E')) for k,v in sorted(maxima.items())},
                'count_interpretation':'Inertia/spectrum agreement covers every positive critical parameter through the cap in the declared finite bases; no continuum completeness certificate.',
                'continuum_completeness_certified':False,'empirical_validation':False,'control_authority':'none'}
