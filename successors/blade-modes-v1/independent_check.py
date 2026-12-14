"""Independent FE-field audit and polynomial Ritz comparison; no modal import."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import spectral


def mul(a,b):
    out=[D(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out


def integral(p):return sum((x/D(i+1) for i,x in enumerate(p)),D(0))
def diff(p):return [i*p[i] for i in range(1,len(p))] or [D(0)]
def text(x):return '0' if x==0 else format(x,'.50E')


def field(vector,elements,kappa,eta,lam):
    h=D(1)/elements
    mass=bend=geo=D(0);ka=[D(0)]*len(vector);ma=[D(0)]*len(vector);polys=[]
    H=[[D(1),D(0),D(-3),D(2)],[D(0),h,-2*h,h],
       [D(0),D(0),D(3),D(-2)],[D(0),D(0),-h,h]]
    for e in range(elements):
        a,b,c,d=vector[2*e:2*e+4]
        p=[a,h*b,-3*a-2*h*b+3*c-h*d,2*a+h*b-2*c+h*d]
        p1=[x/h for x in diff(p)];p2=[x/h for x in diff(p1)]
        s=D(e)/elements;n=[kappa*(1-s)*(2*eta+1+s)/2,-kappa*(eta+s)*h,-kappa*h*h/2]
        mass+=h*integral(mul(p,p));bend+=h*integral(mul(p2,p2));geo+=h*integral(mul(n,mul(p1,p1)));polys.append(p)
        for i,shape in enumerate(H):
            d1=[x/h for x in diff(shape)];d2=[x/h for x in diff(d1)]
            ka[2*e+i]+=h*(integral(mul(p2,d2))+integral(mul(n,mul(p1,d1))))
            ma[2*e+i]+=h*integral(mul(p,shape))
    residual=max(abs(a-lam*b) for a,b in zip(ka[2:],ma[2:]))/max(D(1),max(abs(x) for x in ka[2:]),max(abs(lam*x) for x in ma[2:]))
    return mass,bend,geo,residual,polys


def crossings(rows):
    out=[]
    for rank in range(3):
        for harmonic in (1,2,3):
            for a,b in zip(rows,rows[1:]):
                x,y=a['frequencies'][rank]-D(harmonic)*D(a['rpm'])/60,b['frequencies'][rank]-D(harmonic)*D(b['rpm'])/60
                if abs(x)<=D('1e-4') or abs(y)<=D('1e-4'):
                    out.append({'rank':rank+1,'harmonic':harmonic,'rpm_interval':[a['rpm'],b['rpm']],'classification':'endpoint_near_grid_line'})
                elif x*y<0:
                    out.append({'rank':rank+1,'harmonic':harmonic,'rpm_interval':[a['rpm'],b['rpm']],'classification':'finite_basis_sign_change'})
    return out


def check(report,card,protocol):
    with localcontext(spectral.context()):
        if report['empirical_validation'] is not False or report['flight_authority']!='none' or report['control_authority']!='none' or report['independent_physical_confirmation'] is not False:
            raise ValueError('report authority/evidence differs')
        schedule=protocol['rpm_values']
        if report['scheduled_cases']!=13 or report['scheduled_mesh_solves']!=39 or report['scheduled_eigenpairs']!=117 or [x['rpm'] for x in report['cases']]!=schedule:
            raise ValueError('complete ordered13-case schedule required')
        if report['physical_feasibility']!='not_established' or report['units']!={'frequency':'Hz','RPM':'revolutions/min','lambda':'omega_n^2*mu*L^4/EI','shape':'dimensionless arbitrary amplitude'}:
            raise ValueError('physical feasibility or units differ')
        count=0;errors=[];maxima={};references=[];crossing_rows=[];FE_rows=[];prior_speed={};basis_solves=0
        def near(label,a,b,tol='1e-35'):
            nonlocal count
            count+=1;a,b=D(a),D(b);gap=abs(a-b)/max(D(1),abs(a),abs(b));key=label.split('/')[-1];maxima[key]=max(maxima.get(key,D(0)),gap)
            if not a.is_finite() or gap>D(tol):errors.append(label)
        roots=spectral.zero_spin_roots()
        for case in report['cases']:
            rpm=case['rpm'];eta,kappa,scale2=spectral.physical(card,rpm);de,dk=spectral.dec(eta),spectral.dec(kappa);scale=spectral.dec(scale2).sqrt();pi=spectral.dec(spectral.PI)
            if 'retained_failure' in case:errors.append(rpm+'/case_failure');continue
            if case['model_regime_admitted'] is not True or case['empirical_validation'] is not False or case['flight_authority']!='none' or case['control_authority']!='none':
                raise ValueError('case regime or authority differs')
            near(rpm+'/eta',case['parameters']['eta'],de);near(rpm+'/kappa',case['parameters']['kappa'],dk)
            near(rpm+'/omega_scale',case['parameters']['omega_scale'],scale)
            g,m=card['geometry'],card['material'];strain=F(m['density_kg_m3'])*(F(rpm)*2*spectral.PI/60)**2*F(g['span_m'])**2*(eta+F(1,2))/F(m['youngs_modulus_Pa'])
            near(rpm+'/axial_strain',case['parameters']['maximum_centrifugal_axial_strain'],spectral.dec(strain))
            if F(g['span_m'])/F(g['thickness_m'])<F(card['criteria']['min_slenderness']) or strain>F(card['criteria']['max_normal_strain']):
                errors.append(rpm+'/authored_model_regime')
            reference_orders=[];previous=None
            for order in protocol['independent_orders']:
                ref=spectral.solve(eta,kappa,order);basis_solves+=1
                for mode in ref['modes']:
                    mode['frequency_Hz']=mode['lambda'].sqrt()*scale/(2*pi)
                if previous:
                    for a,b in zip(previous['modes'],ref['modes']):
                        if b['lambda']-a['lambda']>D('1e-32')*max(1,abs(a['lambda'])):errors.append(rpm+'/polynomial_nested_monotonicity')
                previous=ref;reference_orders.append(ref)
            low,ref=reference_orders[-2:]
            for a,b in zip(low['modes'],ref['modes']):
                near(rpm+'/spectral_refinement_frequency',a['frequency_Hz'],b['frequency_Hz'],protocol['spectral_refinement_relative_frequency'])
                for x,y in zip(a['quarter_span_shape'],b['quarter_span_shape']):near(rpm+'/spectral_refinement_shape',x,y,protocol['spectral_refinement_scaled_shape'])
            reference_frequencies=[x['frequency_Hz'] for x in ref['modes']];crossing_rows.append({'rpm':rpm,'frequencies':reference_frequencies})
            if [x['elements'] for x in case['meshes']]!=protocol['elements']:raise ValueError('mesh denominator differs')
            previous_mesh=None
            for mesh in case['meshes']:
                n=mesh['elements'];label=rpm+'/'+str(n)
                if 'retained_failure' in mesh:errors.append(label+'/mesh_failure');continue
                near(label+'/mesh_eta',mesh['eta'],de);near(label+'/mesh_kappa',mesh['kappa'],dk)
                if len(mesh['modes'])!=3 or [x['rank'] for x in mesh['modes']]!=[1,2,3]:raise ValueError('mode denominator/order differs')
                if mesh['normalization']!='integral_0^1 phi^2 ds=1; free-tip phi positive; arbitrary amplitude':raise ValueError('normalization differs')
                polys=[]
                for mode in mesh['modes']:
                    rank=mode['rank'];lam=D(mode['lambda']);v=[D(x) for x in mode['vector']]
                    if len(mode['quarter_span_shape'])!=5 or len(mode['harmonic_detuning_Hz'])!=3:raise ValueError('complete probes and harmonics required')
                    if len(v)!=2*(n+1) or v[:2]!=[0,0] or v[-2]<=0:raise ValueError('clamp,phase or shape dimension differs')
                    if mode['inertia_counts']!=[rank-1,rank] or not D(mode['lambda_bracket'][0])<=lam<=D(mode['lambda_bracket'][1]):
                        raise ValueError('discrete indexed bracket metadata differs')
                    if D(mode['lambda_bracket'][1])-D(mode['lambda_bracket'][0])>D('1.01e-26')*max(1,lam):errors.append(label+'/search_bracket_width')
                    mass,bending,geometric,residual,p=field(v,n,dk,de,lam);polys.append(p)
                    for key,expected in [('mass_norm',mass),('bending_form',bending),('geometric_form',geometric),('normalized_eigen_residual',residual)]:near(label+'/'+str(rank)+'/'+key,mode[key],expected)
                    near(label+'/unit_mass',mass,1);near(label+'/Rayleigh',lam,(bending+geometric)/mass)
                    if residual>D('1e-25') or D(mode['normalized_eigen_residual'])>D('1e-25'):errors.append(label+'/weak_eigen_residual')
                    probes=[v[2*(i*n//4)] for i in range(5)]
                    for a,b in zip(mode['quarter_span_shape'],probes):near(label+'/probe_coherence',a,b)
                    frequency=lam.sqrt()*scale/(2*pi);near(label+'/frequency_Hz',mode['frequency_Hz'],frequency)
                    for j,d in enumerate(mode['harmonic_detuning_Hz'],1):near(label+'/harmonic_detuning',d,frequency-D(j)*D(rpm)/60)
                    if previous_mesh:
                        old=D(previous_mesh['modes'][rank-1]['lambda'])
                        if lam-old>D('1e-24')*max(1,old):errors.append(label+'/nested_mesh_monotonicity')
                    speed_key=n,rank
                    if speed_key in prior_speed and lam<prior_speed[speed_key]-D('1e-24')*max(1,lam):errors.append(label+'/spin_monotonicity')
                    prior_speed[speed_key]=lam
                    if n==protocol['elements'][-1]:
                        compare=ref['modes'][rank-1]
                        near(label+'/continuum_approx_frequency',frequency,compare['frequency_Hz'],protocol['finest_mesh_relative_frequency'])
                        for a,b in zip(probes,compare['quarter_span_shape']):near(label+'/continuum_approx_shape',a,b,protocol['finest_mesh_scaled_shape'])
                        if rpm=='0':near(label+'/zero_spin_analytic_frequency',frequency,roots[rank-1].sqrt()*scale/(2*pi),protocol['finest_mesh_relative_frequency'])
                cross=D(0)
                for i in range(3):
                    for j in range(i):
                        dot=sum((integral(mul(polys[i][e],polys[j][e]))/n for e in range(n)),D(0));cross=max(cross,abs(dot))
                near(label+'/mass_orthogonality_metadata',mesh['maximum_mass_cross_inner_product'],cross)
                if cross>D('1e-25'):errors.append(label+'/mass_orthogonality')
                previous_mesh=mesh
            FE_rows.append({'rpm':rpm,'frequencies':[D(m['frequency_Hz']) for m in case['meshes'][-1]['modes']]})
            references.append({'rpm':rpm,'orders':reference_orders})
        expected=crossings(FE_rows);reference_crossings=crossings(crossing_rows)
        if report['harmonic_crossing_intervals']!=expected:errors.append('FE_harmonic_crossing_intervals')
        if expected!=reference_crossings:errors.append('independent_harmonic_crossing_intervals')
        return {'status':'PASS' if not errors else 'RETAINED_DENIALS','checks':count,'errors':errors,
                'independent_basis_solves':basis_solves,'independent_eigenpairs':basis_solves*3,
                'references':references,'harmonic_crossing_intervals':reference_crossings,
                'maximum_scaled_gaps':{k:text(v) for k,v in sorted(maxima.items())},
                'independence':'Exact-rational global polynomial integrals and mass-whitened Jacobi, no FE solver import; shared continuum assumptions and inputs',
                'continuum_error_certified':False,'empirical_validation':False,'flight_authority':'none'}
