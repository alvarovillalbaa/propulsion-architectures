"""Independent integral, ledger and step-refinement verification."""
import argparse
from decimal import Decimal, localcontext
import json
from common import compare, read, write
from propulsion_architectures import evaluate
from study import transformed


def diagnostics():
    intervals=0;max_energy=0.;max_mass=0.;refinements=[];analytic=[]
    for chain in ('battery','conventional','saf','hydrogen_fc','hydrogen_combustion'):
        c=read('component_cards/'+chain+'.json');m=read('reference_missions/light.json')
        m['segments']=[dict(m['segments'][0],duration_s=1800,shaft_W=[10000,10000],reserve=True)]
        c['ratings']['continuous_fraction']=1;c['auxiliary_fraction']=0;c['carrier']['storage_loss_fraction']=0
        for key,curve in c['efficiency_maps'].items():
            eff=.8 if key=='discharge' else .5 if key=='converter' else 1.
            curve['points']=[[0,eff],[1,eff]]
        r=evaluate(m,c,trace=True,fc_fraction=1,ablation='buffer_transients')
        expected=10000*1800/(.8 if chain=='battery' else .5)
        # FC rate-disabled, full rating meets all demand; zero buffer draw.
        residual=abs(r['gross_source_J']-expected)/expected
        assert residual<=.001
        analytic.append({'chain':chain,'expected_source_J':expected,'actual_source_J':r['gross_source_J'],'relative_error':residual})
    cases=read('experiments/main-v2-missions.json.gz')
    # One entire case per synthetic world plus both ambient extremes.
    selected=[c for c in cases if c['duration_factor']==1]
    for case in selected:
        for chain in ('battery','conventional','saf','hydrogen_fc','hydrogen_combustion'):
            card=transformed(read('component_cards/'+chain+'.json'),case['factors'])
            rs=[evaluate(case['mission'],card,step_s=s,trace=(s==30)) for s in (30,15,7.5)]
            diffs=[abs(rs[i]['gross_source_J']-rs[2]['gross_source_J'])/rs[2]['gross_source_J'] for i in (0,1)]
            assert max(diffs)<=.01,(case['mission']['id'],chain,diffs)
            refinements.append({'scenario':case['mission']['id'],'chain':chain,'relative_energy_to_7_5s':diffs,
                                'temperature_30_vs_7_5_K':abs(rs[0]['maximum_coolant_K']-rs[2]['maximum_coolant_K']),
                                'statuses':[r['status'] for r in rs],
                                'buffer_peak_refinement_W':[r['buffer_peak_W'] for r in rs]})
            if chain=='hydrogen_fc':
                assert max(r['buffer_peak_W'] for r in rs)-min(r['buffer_peak_W'] for r in rs)<1e-6
            r=rs[0]
            with localcontext() as ctx:
                ctx.prec=40
                D=lambda v:Decimal(str(v))
                for row in r['trajectory']:
                    residual=D(row['source_J'])-sum((D(row['shaft_W'])*D(row['dt_s']),D(row['storage_lost_J']),D(row['exhaust_J']),D(row['rejected_J']),D(row['thermal_change_J'])))
                    error=float(abs(residual)/max(Decimal(1),D(row['source_J'])))
                    max_energy=max(max_energy,error);intervals+=1
                carrier=card['carrier'];buf=card['buffer']
                mass=D(r['energy']['carrier_withdrawn_J'])/(D(carrier['energy_J_kg'])*D(carrier['usable_fraction'])*(1-D(carrier['degradation_fraction'])))
                expected=mass*(1+D(carrier['tank_kg_per_kg']))+D(r['mass_ledger_kg']['cooling'])
                for comp in card['components'].values():
                    peak=max(max(s['shaft_W']) for s in case['mission']['segments'])
                    expected+=D(peak if comp['rating_basis']=='shaft_peak' else r['converter_rating_W'])/D(comp['W_kg'])
                expected+=max(D(r['energy']['buffer_withdrawn_J'])/(D(buf['energy_J_kg'])*D(buf['usable_fraction'])),D(r['buffer_peak_W'])/D(buf['power_W_kg']))
                max_mass=max(max_mass,float(abs(expected-D(r['installed_mass_kg']))/max(Decimal(1),expected)))
                # Independent exact integral of the linear prescribed demand.
                shaft=sum(D(s['duration_s'])*(D(s['shaft_W'][0])+D(s['shaft_W'][1]))/2 for s in case['mission']['segments'])
                assert abs(shaft-D(r['energy']['shaft_J']))/shaft < Decimal('1e-12')
    assert max_energy<1e-12 and max_mass<.001
    return {'constant_analytic':analytic,'independent_decimal_intervals':intervals,
            'maximum_normalized_energy_residual':max_energy,'maximum_normalized_mass_error':max_mass,
            'step_refinement_cases':refinements,'maximum_refinement_energy_error':max(max(x['relative_energy_to_7_5s']) for x in refinements),
            'physical_validation':False,'purpose':'Numerical solution verification only'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();r=diagnostics()
    if a.check:compare(read('validation/diagnostics-v2.json'),r)
    else:write('validation/diagnostics-v2.json',r)
    print(json.dumps({k:v for k,v in r.items() if k not in ('constant_analytic','step_refinement_cases')}))
