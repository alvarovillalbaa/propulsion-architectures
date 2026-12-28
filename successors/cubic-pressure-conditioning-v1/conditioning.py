"""Same-T pure-stream endpoint conditioning; signed heat/work and authored losses."""
from decimal import Context, Decimal as D, localcontext, ROUND_HALF_EVEN, InvalidOperation
import re

SPECIES = ('H2_g','O2_g','H2O_g')
PROFILES = {'reversible':('1','1'),'lossy':('0.8','0.8')}
NUMBER = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]{1,3})?\Z',re.ASCII)


def context():
    return Context(prec=80,rounding=ROUND_HALF_EVEN,Emin=-999999,Emax=999999)


def number(s):
    if type(s) is not str or len(s)>160 or not NUMBER.fullmatch(s):
        raise ValueError('bounded numeric string required')
    try:
        x = D(s)
    except InvalidOperation as e:
        raise ValueError('invalid decimal') from e
    if not x.is_finite() or abs(x)>D('1e30'):
        raise ValueError('finite bounded numeric string required')
    return x


def text(x):
    if not x.is_finite():
        raise ValueError('nonfinite output')
    return '0' if x==0 else format(x,'.60E')


def leg(T, source, target, moles, eta_compression, eta_expansion):
    """Work on stream positive; heat into stream positive; steady-flow dh=w+q."""
    with localcontext(context()):
        T,n = number(T),number(moles)
        ec,ee = number(eta_compression),number(eta_expansion)
        if not 0<ec<=1 or not 0<ee<=1 or n<=0 or T<=0:
            raise ValueError('invalid authored isothermal work efficiency or basis')
        if source['species']!=target['species'] or source['species'] not in SPECIES:
            raise ValueError('stream identity differs')
        pin,pout = number(source['pressure_Pa']),number(target['pressure_Pa'])
        if pin<=0 or pout<=0:
            raise ValueError('pressure must be positive')
        for state in (source,target):
            if abs(number(state['h_J_mol'])-T*number(state['s_J_mol_K'])-number(state['mu_J_mol']))>D('1e-45'):
                raise ValueError('stream Gibbs identity differs')
        dh = n*(number(target['h_J_mol'])-number(source['h_J_mol']))
        ds = n*(number(target['s_J_mol_K'])-number(source['s_J_mol_K']))
        w = n*(number(target['mu_J_mol'])-number(source['mu_J_mol']))
        if abs(w-dh+T*ds)>D('1e-45'):
            raise ValueError('stream differential Gibbs identity differs')
        if pin==pout:
            if any(abs(x)>D('1e-45') for x in (w,dh,ds)):
                raise ValueError('equal endpoints differ')
            mode,actual = 'unchanged',w
        elif pout>pin:
            if w<=0:
                raise ValueError('compression chemical potential direction differs')
            mode,actual = 'compression',w/ec
        else:
            if w>=0:
                raise ValueError('expansion chemical potential direction differs')
            mode,actual = 'expansion',w*ee
        loss = actual-w
        if loss<0:
            raise ValueError('negative lost work')
        q = dh-actual
        return {'species':source['species'],'moles':moles,'pressure_in_Pa':str(pin),'pressure_out_Pa':str(pout),
                'direction':mode,**{k:text(v) for k,v in {'delta_h_J':dh,'delta_s_J_K':ds,
                  'reversible_work_on_J':w,'actual_work_on_J':actual,'lost_work_J':loss,
                  'heat_into_stream_J':q,'entropy_generated_J_K':loss/T,
                  'first_law_residual_J':dh-actual-q,'second_law_residual_J_K':ds-q/T-loss/T}.items()}}


def evaluate(source, reference, profile):
    with localcontext(context()):
        if profile not in PROFILES or source['temperature_K']!=reference['temperature_K']:
            raise ValueError('profile or common temperature differs')
        T = number(source['temperature_K'])
        for packet in (source,reference):
            if packet['empirical_validation'] is not False or packet['control_authority']!='none':
                raise ValueError('unsupported source evidence or authority')
            if [s['species'] for s in packet['species']]!=list(SPECIES):
                raise ValueError('ordered species differ')
            for item,nu in zip(packet['species'],('-1','-0.5','1')):
                if number(item['stoichiometry'])!=D(nu):
                    raise ValueError('stoichiometry differs')
        if any(number(s['pressure_Pa'])!=100000 for s in reference['species']):
            raise ValueError('reference endpoints are not100000Pa')
        ec,ee = PROFILES[profile]
        legs = [leg(str(T),reference['species'][i],source['species'][i],n,ec,ee) for i,n in ((0,'1'),(1,'0.5'))]
        legs.append(leg(str(T),source['species'][2],reference['species'][2],'1',ec,ee))
        total = lambda field:sum((number(x[field]) for x in legs),D(0))
        wrev,wa,loss,q,sg = (total(k) for k in ('reversible_work_on_J','actual_work_on_J','lost_work_J','heat_into_stream_J','entropy_generated_J_K'))
        gross = number(source['reaction']['reversible_work_J'])
        refwork = number(reference['reaction']['reversible_work_J'])
        cellq = number(source['reaction']['heat_rejected_J'])
        net,qout = gross-wa,cellq-q
        dhref,dsref = (number(reference['reaction'][k]) for k in ('delta_h_J','delta_s_J_K'))
        values = {'gross_reversible_reaction_work_J':gross,'reference_reversible_work_J':refwork,
                  'conditioning_reversible_work_on_J':wrev,'conditioning_actual_work_on_J':wa,
                  'conditioning_lost_work_J':loss,'conditioning_heat_into_streams_J':q,
                  'reactor_heat_rejected_J':cellq,'total_heat_rejected_J':qout,'net_available_work_J':net,
                  'entropy_generated_J_K':sg,'reference_delta_h_J':dhref,'reference_delta_s_J_K':dsref,
                  'first_law_residual_J':net+qout+dhref,'second_law_residual_J_K':dsref+qout/T-sg,
                  'pressure_work_identity_residual_J':gross-refwork-wrev,
                  'net_loss_identity_residual_J':net+loss-refwork}
        return {'case_id':source['case_id']+'-'+profile,'producer_case_id':source['case_id'],
                'temperature_K':str(T),'work_profile':profile,'authored_efficiencies':{'compression':ec,'expansion':ee},
                'legs':legs,'ledger':{k:text(v) for k,v in values.items()},
                'reactive_mass_basis_g':{'H2_consumed':'2.01588','O2_consumed':'15.9994','H2O_produced':'18.01528'},
                'evidence_class':'PR_reference_accounting_plus_authored_isothermal_loss_sensitivity',
                'empirical_validation':False,'global_aircraft_feasibility':'unknown','control_authority':'none'}
