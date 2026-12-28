"""Independent log-pressure path integrals; no EN-02 Python imports."""
from decimal import Context, Decimal as D, localcontext, ROUND_HALF_EVEN
from functools import lru_cache
import importlib.util
from pathlib import Path

R = D('8.31446261815324')
SPECIES = ('H2_g','O2_g','H2O_g')


def context():
    return Context(prec=100,rounding=ROUND_HALF_EVEN,Emin=-999999,Emax=999999)


def legacy_shomate():
    """Reuse the frozen AE-03 rational polynomial helper, not producer code."""
    p = Path(__file__).resolve().parent.parent/'pressure-conditioning-v1/pressure_conditioning.py'
    spec = importlib.util.spec_from_file_location('ae03_frozen_ideal_reference',p)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.shomate


@lru_cache(maxsize=2)
def gaussian(n):
    with localcontext(context()):
        pi = D('3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679')
        def cosine(t):
            total,term = D(1),D(1)
            for k in range(1,110):
                term *= -t*t/((2*k-1)*(2*k))
                total += term
                if abs(term)<D('1e-96'):
                    return total
            raise ValueError('cosine budget exhausted')
        def polynomial(x):
            p0,p1 = D(1),x
            for k in range(2,n+1):
                p0,p1 = p1,((2*k-1)*x*p1-(k-1)*p0)/k
            return p1,n*(x*p1-p0)/(x*x-1)
        answer=[]
        for i in range(1,n+1):
            x=cosine(pi*(D(i)-D('.25'))/(D(n)+D('.5')))
            for _ in range(35):
                pn,dp=polynomial(x);step=pn/dp;x-=step
                if abs(step)<D('1e-95'):
                    break
            else:
                raise ValueError('Legendre budget exhausted')
            _,dp=polynomial(x)
            answer.append(((x+1)/2,1/((1-x*x)*dp*dp)))
        return tuple(sorted(answer))


def _volume(T,p,card):
    tc,pc,w=(D(card[k]) for k in ('Tc_K','pc_Pa','acentric'))
    k=D('.37464')+w*(D('1.54226')-D('.26992')*w)
    q=(T/tc).sqrt();f=1+k*(1-q)
    ac=D('.45724')*R*R*tc*tc/pc
    a,aT,b=ac*f*f,-ac*f*k*q/T,D('.07780')*R*tc/pc
    def equation(v):
        den=v*v+2*b*v-b*b
        pv=-R*T/(v-b)**2+a*(2*v+2*b)/den**2
        pt=R/(v-b)-aT/den
        return R*T/(v-b)-a/den-p,pv,pt
    low,high=R*T/(2*p),D('1.5')*R*T/p+4*b
    if low<=b or equation(low)[0]<=0 or equation(high)[0]>=0:
        raise ValueError('dilute vapor volume bracket refused')
    v=R*T/p
    for _ in range(220):
        residual,pv,pt=equation(v)
        if abs(residual)<p*D('1e-90'):
            if pv>=0:raise ValueError('unstable vapor')
            return v,-pt/pv
        if residual>0:low=v
        else:high=v
        next_v=v-residual/pv
        v=next_v if low<next_v<high else (low+high)/2
    raise ValueError('volume budget exhausted')


def departures(Ts,ps,card,n=64):
    """Integrate from p=0; ideal singularity analytically removed."""
    with localcontext(context()):
        T,p=D(Ts),D(ps);I,IT=D(0),D(0)
        for x,w in gaussian(n):
            v,vT=_volume(T,p*x,card)
            z=p*x*v/(R*T)
            zT=p*x/R*(vT/T-v/T**2)
            I+=w*(z-1)/x
            IT+=w*zT/x
        return {'g':R*T*I,'h':-R*T*T*IT,'s':-R*(I+T*IT)}


def path(Ts,pins,pouts,card,n=64):
    """Integrate v dp and -v_T dp using log(p); signed orientation retained."""
    with localcontext(context()):
        T,pin,pout=D(Ts),D(pins),D(pouts)
        if pin<=0 or pout<=0:raise ValueError('positive pressure required')
        a,b=pin.ln(),pout.ln();w,ds=D(0),D(0)
        for x,weight in gaussian(n):
            p=(a+(b-a)*x).exp()
            v,vT=_volume(T,p,card)
            w+=weight*p*v*(b-a)
            ds-=weight*p*vT*(b-a)
        return {'w':w,'s':ds,'h':w+T*ds}


def check(report,producer,parameters,nist,old_ideal,tolerance,closure_absolute='1e-45'):
    with localcontext(context()):
        if report['empirical_validation'] is not False or report['control_authority']!='none' or report['independent_physical_confirmation'] is not False or report['source_conditions_reused'] is not True:
            raise ValueError('report evidence boundary differs')
        if report['units']!={'energy':'J/mol H2 consumed','entropy':'J/(mol H2 K)','pressure':'Pa','temperature':'K'}:
            raise ValueError('report units differ')
        if report['case_count']!=36 or len(report['cases'])!=36:
            raise ValueError('scheduled denominator differs')
        helper=legacy_shomate();checks=0;errors=[];maxima={};refinement=D(0)
        cache={};path_cache={}
        def close(label,actual,expected):
            nonlocal checks
            checks+=1;a,e=D(actual),D(expected);gap=abs(a-e)
            key=label.split('/')[-1];maxima[key]=max(maxima.get(key,D(0)),gap)
            if not a.is_finite() or gap>D(tolerance['absolute'])+D(tolerance['relative'])*max(abs(a),abs(e)):
                errors.append(label)
        def closure(label,actual):
            if abs(D(actual))>D(closure_absolute):errors.append(label+'/primary_closure_gate')
        def properties(T,p,sid):
            nonlocal refinement
            key=T,p,sid
            if key not in cache:
                spec=nist['species'][sid]
                branch=spec['branches'][1 if sid=='O2_g' and D(T)>=700 else 0]
                ideal=helper(branch,D(T))
                res=departures(T,p,parameters['species'][sid])
                low=departures(T,p,parameters['species'][sid],32)
                for k in res:
                    gap=abs(res[k]-low[k]);refinement=max(refinement,gap/max(1,abs(res[k])))
                    if gap>D(tolerance['absolute'])+D(tolerance['relative'])*max(abs(res[k]),abs(low[k])):
                        errors.append('/refinement/properties/'+str(key)+'/'+k)
                h=ideal['h_J_mol']+res['h']
                s=ideal['s_standard_J_mol_K']-R*(D(p)/100000).ln()+res['s']
                mu=ideal['h_J_mol']-D(T)*(ideal['s_standard_J_mol_K']-R*(D(p)/100000).ln())+res['g']
                cache[key]={'h':h,'s':s,'mu':mu}
            return cache[key]
        old_by_id={x['case_id']:x for x in old_ideal['rows']}
        expected_order=[x['case_id']+'-'+profile for x in producer['cases'] for profile in ('reversible','lossy')]
        if [x['case_id'] for x in report['cases']]!=expected_order:
            raise ValueError('case order or identities differ')
        for row in report['cases']:
            if 'retained_failure' in row:
                errors.append(row['case_id']+'/retained_failure');continue
            case_id=row['case_id'];sid=row['producer_case_id'];profile=row['work_profile']
            if profile not in ('reversible','lossy') or case_id!=sid+'-'+profile:
                raise ValueError('row identity differs')
            source=next(x for x in producer['cases'] if x['case_id']==sid)
            T=source['temperature_K'];temp=D(T)
            if row['temperature_K']!=T or row['empirical_validation'] is not False or row['control_authority']!='none' or row['global_aircraft_feasibility']!='unknown' or row['evidence_class']!='PR_reference_accounting_plus_authored_isothermal_loss_sensitivity':
                raise ValueError('row scope differs')
            eta=D(1) if profile=='reversible' else D('.8')
            if row['authored_efficiencies']!={'compression':str(eta),'expansion':str(eta)}:
                raise ValueError('authored efficiency metadata differs')
            for k,v in {'H2_consumed':'2.01588','O2_consumed':'15.9994','H2O_produced':'18.01528'}.items():
                close(case_id+'/mass/'+k,row['reactive_mass_basis_g'][k],v)
            gross,cellq,dhref,dsref=D(0),D(0),D(0),D(0)
            wa=wr=lost=qtotal=sgen=D(0)
            if len(row['legs'])!=3:raise ValueError('leg count differs')
            for item,fluid,nu,n in zip(row['legs'],source['species'],(-1,D('-.5'),1),(D(1),D('.5'),D(1)),strict=True):
                name=fluid['species'];p=fluid['pressure_Pa']
                state=properties(T,p,name);ref=properties(T,'100000',name)
                gross-=nu*state['mu'];cellq-=temp*nu*state['s'];dhref+=nu*ref['h'];dsref+=nu*ref['s']
                pin,pout=('100000',p) if nu<0 else (p,'100000')
                key=T,pin,pout,name
                if key not in path_cache:
                    integrated=path(T,pin,pout,parameters['species'][name])
                    low=path(T,pin,pout,parameters['species'][name],32)
                    for k in integrated:
                        gap=abs(integrated[k]-low[k]);refinement=max(refinement,gap/max(1,abs(integrated[k])))
                        if gap>D(tolerance['absolute'])+D(tolerance['relative'])*max(abs(integrated[k]),abs(low[k])):
                            errors.append('/refinement/path/'+str(key)+'/'+k)
                    path_cache[key]=integrated
                integrated=path_cache[key]
                w,ds,dh=(n*integrated[k] for k in ('w','s','h'))
                actual=w/eta if D(pout)>D(pin) else w*eta
                loss=actual-w;q=dh-actual;sg=loss/temp
                direction='compression' if D(pout)>D(pin) else 'expansion' if D(pout)<D(pin) else 'unchanged'
                if item['species']!=name or D(item['moles'])!=n or item['pressure_in_Pa']!=pin or item['pressure_out_Pa']!=pout or item['direction']!=direction:
                    raise ValueError('leg identity or direction differs')
                values={'delta_h_J':dh,'delta_s_J_K':ds,'reversible_work_on_J':w,'actual_work_on_J':actual,
                        'lost_work_J':loss,'heat_into_stream_J':q,'entropy_generated_J_K':sg,
                        'first_law_residual_J':D(0),'second_law_residual_J_K':D(0)}
                for k,e in values.items():close(case_id+'/'+name+'/'+k,item[k],e)
                for k in ('first_law_residual_J','second_law_residual_J_K'):
                    closure(case_id+'/'+name+'/'+k,item[k])
                # A separate endpoint identity checks the path's caloric integrals.
                start,end=(ref,state) if nu<0 else (state,ref)
                close(case_id+'/'+name+'/path_vs_mu',w,n*(end['mu']-start['mu']))
                close(case_id+'/'+name+'/path_vs_h',dh,n*(end['h']-start['h']))
                close(case_id+'/'+name+'/path_vs_s',ds,n*(end['s']-start['s']))
                wa+=actual;wr+=w;lost+=loss;qtotal+=q;sgen+=sg
            refwork=-(dhref-temp*dsref);net=gross-wa;qout=cellq-qtotal
            values={'gross_reversible_reaction_work_J':gross,'reference_reversible_work_J':refwork,
                    'conditioning_reversible_work_on_J':wr,'conditioning_actual_work_on_J':wa,
                    'conditioning_lost_work_J':lost,'conditioning_heat_into_streams_J':qtotal,
                    'reactor_heat_rejected_J':cellq,'total_heat_rejected_J':qout,'net_available_work_J':net,
                    'entropy_generated_J_K':sgen,'reference_delta_h_J':dhref,'reference_delta_s_J_K':dsref,
                    'first_law_residual_J':D(0),'second_law_residual_J_K':D(0),
                    'pressure_work_identity_residual_J':D(0),'net_loss_identity_residual_J':D(0)}
            if set(row['ledger'])!=set(values):raise ValueError('ledger fields differ')
            for k,e in values.items():close(case_id+'/'+k,row['ledger'][k],e)
            for k in ('first_law_residual_J','second_law_residual_J_K','pressure_work_identity_residual_J','net_loss_identity_residual_J'):
                closure(case_id+'/'+k,row['ledger'][k])
            oldnet=D(old_by_id[case_id]['result']['work_heat_entropy']['net_available_work_J_mol'])
            close(case_id+'/old_ideal_net_available_work_J',row['old_ideal_net_available_work_J'],oldnet)
            close(case_id+'/net_PR_minus_old_ideal_J',row['net_PR_minus_old_ideal_J'],net-oldnet)
        return {'status':'PASS' if not errors else 'RETAINED_DENIALS','checks':checks,'errors':errors,
                'reaction_efficiency_cases':36,'unique_species_states':len(cache),'unique_signed_paths':len(path_cache),
                'maximum_normalized_32_to_64_refinement':format(refinement,'.45E'),
                'maximum_absolute_gaps_by_field':{k:format(v,'.45E') for k,v in sorted(maxima.items())},
                'method':'physical-volume EOS, log-pressure work/Maxwell caloric path integrals, independently reconstructed NIST reference',
                'independence':'No EN02 Python imports; reused frozen AE03 rational Shomate helper; shared EOS and parameters',
                'empirical_validation':False,'control_authority':'none'}
