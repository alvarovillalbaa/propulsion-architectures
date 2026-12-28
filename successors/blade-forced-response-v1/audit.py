"""Polynomial-basis comparison and independent FE-field integral readback."""
from decimal import Decimal as D, localcontext
import response as r
import reference

def field_readback(u,n,p,shape):
    """Integrate reconstructed cubic fields directly; no imported FE matrices."""
    qb=qg=qm=D(0); weak=[r.Z() for _ in range(2*n)]
    h=D(1)/n; H=r.shapes(h)
    for start,_,coef in r.fe_pieces(u,n):
        first=[v/h for v in r.derivative(coef)]
        second=[v/h for v in r.derivative(first)]
        q=[p['eta']+D('.5')-p['eta']*start-start*start/2,-(p['eta']+start)*h,-h*h/2]
        def normint(a,weight):return (h*r.integral(r.product(weight,r.product([v.conj() for v in a],a)))).r
        qm+=normint(coef,[1]);qb+=normint(second,[1]);qg+=normint(first,q)
        f=[1] if shape=='uniform' else [2*start,2*h]
        for j,test in enumerate(H):
            dof=2*int(start*n)+j-2
            if dof<0:continue
            d1=[v/h for v in r.derivative(test)]; d2=[v/h for v in r.derivative(d1)]
            bending=h*r.integral(r.product(second,d2))
            geo=h*r.integral(r.product(q,r.product(first,d1)))
            mass=h*r.integral(r.product(coef,test))
            force=p['force_scale']*h*r.integral(r.product(f,test))
            weak[dof]=weak[dof]+bending+p['kappa']*geo+ r.Z(-p['drive2'],p['gamma'])*mass-force
    denominator=max(abs(p['force_scale']*v) for v in r.load(n,shape))
    return {'bending':qb,'geometric_unit':qg,'mass':qm},max(abs(v) for v in weak)/denominator

def gap(a,b):return abs(a-b)/max(D('1e-50'),abs(a),abs(b))
def probe_gap(a,b):
    va=[r.decoded(x) for x in a['probes_u']];vb=[r.decoded(x) for x in b['probes_u']]
    return max(abs(x-y) for x,y in zip(va,vb))/max(abs(x) for x in vb)

def check(report,card,protocol,cases,lambda0):
    errors=[];checks=0; maxima={}; refs=[]
    def gate(label,condition,value=None):
        nonlocal checks
        checks+=1
        if not condition:errors.append(label)
        if value is not None:maxima[label.split(':')[0]]=max(maxima.get(label.split(':')[0],D(0)),value)
    gate('coverage',len(report['cases'])==60 and [x['case'] for x in report['cases']]==cases)
    gate('proof_limits',report['empirical_validation'] is False and report['control_authority']=='none' and report['qualified_strength_or_rotor_safety'] is False)
    gate('matrix_metadata',report['unit_force_cases']==60 and report['scheduled_FE_solves']==180 and report['force_N_alternatives']==['1','50'])
    with localcontext(r.parent('spectral.py').context()):
        for index,(row,case) in enumerate(zip(report['cases'],cases)):
            if 'retained_failure' in row:
                gate('primary_failure:'+str(index),False);continue
            gate('mesh_coverage:'+str(index),set(row['meshes'])=={'16','32','64'})
            reference_rows={}
            try:
                for order in protocol['independent_orders']:
                    result,p,pieces=reference.solve(card,case['rpm'],case['harmonic'],case['zeta_ref'],lambda0,case['load_shape'],order)
                    for metric in ('scaled_weak_residual','power_relative_gap','real_dynamic_identity_relative_gap'):
                        gate('reference_'+metric+':'+str(index),result[metric]<=D('1e-35'),result[metric])
                    if order==24:result['regime_by_force']=r.regimes(card,p,pieces)
                    reference_rows[str(order)]=result
                fine=row['meshes']['64']; p=r.physical(card,case['rpm'],case['harmonic'],case['zeta_ref'],lambda0)
                u=[r.decoded(v) for v in fine['vector']]
                gate('fine_vector_size:'+str(index),len(u)==128)
                pieces=r.fe_pieces(u,64)
                actual_probes=[]
                for k in range(9):
                    s=D(k)/8;start,h,coef=next(v for v in pieces if v[0]<=s<=v[0]+v[1])
                    actual_probes.append(r.evaluate(coef,(s-start)/h).pair())
                gate('fine_field_probes:'+str(index),fine['probes_u']==actual_probes)
                gate('tip_probe_identity:'+str(index),all(x['tip_u']==x['probes_u'][-1] for x in row['meshes'].values()))
                q,res=field_readback(u,64,p,case['load_shape']);gate('reconstructed_weak:'+str(index),res<=D('1e-35'),res)
                for form,value in q.items():
                    diff=gap(value,D(fine['forms'][form]));gate('field_form_'+form+':'+str(index),diff<=D('1e-35'),diff)
                scale=p['EI']/p['L'];ell=r.load(64,case['load_shape'])
                input_power=-scale*p['drive_omega']*sum((v.i*p['force_scale']*f for v,f in zip(u,ell)),D(0))/2
                dissipated=scale*p['drive_omega']*p['gamma']*q['mass']/2
                for name,value in (('input',input_power),('dissipated',dissipated)):
                    delta=gap(value,D(fine['average_power_W'][name]));gate('field_power_'+name+':'+str(index),delta<=D('1e-35'),delta)
                for name,value in (('bending',scale*q['bending']/4),('geometric_increment',scale*p['kappa']*q['geometric_unit']/4),('kinetic',scale*p['drive2']*q['mass']/4)):
                    delta=gap(value,D(fine['average_energy_J'][name]));gate('field_energy_'+name+':'+str(index),delta<=D('1e-35'),delta)
                gate('positive_energy_forms:'+str(index),all(v>0 for v in q.values()))
                gate('finite_field_regimes:'+str(index),row['regime_by_force']==__import__('study').load(__import__('study').encoded(r.regimes(card,p,r.fe_pieces(u,64)))))
                gate('bound_order:'+str(index),all(D(b['lower'])<=D(b['upper']) for rr in row['regime_by_force'] for b in rr['bounds'].values()))
                for mesh,result in row['meshes'].items():
                    for metric in ('scaled_weak_residual','power_relative_gap','real_dynamic_identity_relative_gap'):
                        v=D(result[metric]);gate('FE_'+metric+':'+str(index),v<=D('1e-35'),v)
                    gate('positive_power:'+str(index),D(result['average_power_W']['input'])>0 and D(result['average_power_W']['dissipated'])>0)
                delta=probe_gap(fine,reference_rows['24']);gate('FE64_reference24_probes:'+str(index),delta<=D('1e-5'),delta)
                delta=probe_gap(row['meshes']['32'],fine);gate('FE32_FE64_probes:'+str(index),delta<=D('1e-5'),delta)
                delta=probe_gap(reference_rows['18'],reference_rows['24']);gate('reference18_24_probes:'+str(index),delta<=D('1e-12'),delta)
                for form in q:
                    delta=gap(q[form],reference_rows['24']['forms'][form]);gate('FE64_reference24_'+form+':'+str(index),delta<=D('1e-5'),delta)
                refs.append({'case':case,'orders':reference_rows,'fine_field_weak_residual':res})
            except Exception as e:
                errors.append(str(index)+': '+type(e).__name__+': '+str(e));refs.append({'case':case,'retained_failure':type(e).__name__+': '+str(e)})
    return {'status':'PASS' if not errors else 'FAIL','checks':checks,'errors':errors,'maximum_scaled_gaps':maxima,'references':refs,
            'independent_solves':sum(len(x.get('orders',{})) for x in refs),
            'independence':'Exact-rational global polynomial matrices and independently converted spin; real2N block Gaussian elimination with partial pivoting, distinct from complex banded LDL. FE energy and weak forms reread by integrating reconstructed cubics. Shared Decimal-complex operations, phasor accounting and finite-field Bernstein bounds are disclosed common infrastructure.',
            'continuum_response_error_certified':False,'empirical_validation':False,'control_authority':'none'}
