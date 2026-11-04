"""Deterministic conditional analysis; do not equate synthetic intervals with validation."""
import argparse
from collections import Counter, defaultdict
import csv
import io
import itertools
import json
import math
import random
from statistics import mean

from common import ROOT, compare, read, write
from propulsion_architectures import pareto
from study import transformed


def bootstrap(values):
    if not values:return None
    rng=random.Random(304)
    draws=sorted(mean(rng.choices(values,k=len(values))) for _ in range(2000))
    return {'mean_percent':mean(values),'interval_95_percent':[draws[49],draws[1949]],'groups':len(values),
            'interpretation':'Conditional synthetic group-resampling interval; no empirical population coverage claim'}


def correlation(x,y):
    if len(x)<3:return None
    mx=mean(x);my=mean(y)
    denom=math.sqrt(sum((v-mx)**2 for v in x)*sum((v-my)**2 for v in y))
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/denom if denom else None


def analyze(stage):
    ledger=read(f'results/{stage}-v2/study.json.gz');cases=read(f'experiments/{stage}-v2-missions.json.gz')
    case_by_id={c['mission']['id']:c for c in cases}
    by_case=defaultdict(list);counts=defaultdict(Counter)
    for row in ledger['rows']:
        by_case[row['scenario']].append(row)
        arm='/'.join((row['chain'],row['maturity'],row['ablation'],str(row['fc_fraction'])))
        counts[arm][row['status']]+=1
    base=[r for r in ledger['rows'] if r['maturity']=='common' and r['ablation']=='none']
    groups=defaultdict(list);comparisons=[];frontiers=[];reversals=[];thresholds=[]
    fc_fixed_coverage=fc_grid_coverage=0
    for sid,rows in by_case.items():
        nominal=[r for r in rows if r['maturity']=='common' and r['ablation']=='none' and 'result' in r]
        candidates=[r['result'] for r in rows if r['ablation']=='grid' and r['status']=='conditional']
        fixed=next((r['result'] for r in nominal if r['chain']=='hydrogen_fc' and r['status']=='conditional'),None)
        selected=min(candidates,key=lambda r:r['installed_mass_kg']) if candidates else None
        fc_fixed_coverage+=fixed is not None;fc_grid_coverage+=selected is not None
        comp={'scenario':sid,'group':case_by_id[sid]['group'],'fixed_status':'conditional' if fixed else 'unavailable',
              'grid_status':'conditional' if selected else 'unavailable','mass_reduction_percent':None}
        if fixed and selected:
            comp.update(mass_reduction_percent=100*(fixed['installed_mass_kg']-selected['installed_mass_kg'])/fixed['installed_mass_kg'],
                        selected_fraction=selected['fc_fraction'])
            groups[comp['group']].append(comp['mass_reduction_percent'])
        comparisons.append(comp)
        frontier=pareto([r['result'] for r in nominal])
        frontiers.append({'scenario':sid,'conditional_chains':[r['chain'] for r in frontier],
                          'points':[{'chain':r['chain'],'mass_kg':r['installed_mass_kg'],'source_J':r['gross_source_J']} for r in frontier]})
        for a,b in itertools.combinations(nominal,2):
            x=a['result'];y=b['result']
            simple=x['mass_ledger_kg']['energy_carrier']-y['mass_ledger_kg']['energy_carrier']
            full=x['installed_mass_kg']-y['installed_mass_kg']
            if simple*full<0:
                reversals.append({'scenario':sid,'chains':[a['chain'],b['chain']],
                                  'carrier_only_mass_difference_kg':simple,'full_mass_difference_kg':full,
                                  'statuses':[a['status'],b['status']]})
        for row in nominal:
            r=row['result'];case=case_by_id[sid];m=case['mission']
            c=transformed(read('component_cards/'+row['chain']+'.json'),case['factors'])
            carrier=r['mass_ledger_kg']['energy_carrier'];tank=r['mass_ledger_kg']['containment_insulation']
            fixed_mass=r['installed_mass_kg']-carrier-tank
            available=m['system_mass_limit_kg']-fixed_mass
            thresholds.append({'scenario':sid,'chain':row['chain'],'status':row['status'],
                'maximum_tank_kg_per_kg_to_meet_mass_limit':(m['system_mass_limit_kg']-r['installed_mass_kg']+tank)/carrier,
                'required_carrier_energy_J_kg_at_same_other_parameters':None if available<=0 else c['carrier']['energy_J_kg']*(carrier+tank)/available,
                'interpretation':'Mass threshold only; negative tank allowance means even zero tank mass cannot pass. Other constraints unchanged; required technology not demonstrated.'})
    h2=bootstrap([mean(v) for v in groups.values()])
    h2_result='inconclusive: no complete conditional pairs'
    if h2:
        h2_result='supported within frozen synthetic fixtures' if h2['interval_95_percent'][0]>=2 and fc_grid_coverage>=fc_fixed_coverage else 'not supported at the preregistered 2% threshold'
    # Duration brackets require both alternatives to pass model constraints at endpoints.
    breaks=[]
    grouped=defaultdict(list)
    for row in base:
        c=case_by_id[row['scenario']]
        grouped[(row['group'],c['ambient_K'],row['chain'])].append((c['duration_factor'],row))
    for group,ambient in sorted({(k[0],k[1]) for k in grouped}):
        for other in ('conventional','hydrogen_fc'):
            battery=dict(grouped[(group,ambient,'battery')]);alternative=dict(grouped[(group,ambient,other)])
            ds=sorted(battery)
            brackets=[];eligible=0
            for low,high in zip(ds,ds[1:]):
                quartet=[battery[low],alternative[low],battery[high],alternative[high]]
                if any(x['status']!='conditional' for x in quartet):continue
                eligible+=1
                diff=[battery[d]['result']['installed_mass_kg']-alternative[d]['result']['installed_mass_kg'] for d in (low,high)]
                if diff[0]*diff[1]<=0:brackets.append([low,high])
            breaks.append({'group':group,'ambient_K':ambient,'comparison':'battery/'+other,
                           'duration_factor_brackets':brackets,'eligible_adjacent_pairs':eligible,
                           'conclusion':'bracketed' if brackets else 'no crossing demonstrated on feasible sampled endpoints'})
    sensitivity=[]
    for chain in ('battery','conventional','saf','hydrogen_fc','hydrogen_combustion'):
        group_mass=defaultdict(list)
        for row in base:
            if row['chain']==chain and 'result' in row:
                group_mass[row['group']].append(row['result']['installed_mass_kg'])
        factors={c['group']:c['factors'] for c in cases}
        # Normalize by family mean to avoid aircraft-size confounding.
        family_means={f:mean(v for g,vals in group_mass.items() if g.startswith(f+'-') for v in vals) for f in ('light','regional')}
        keys=sorted(group_mass);outcome=[mean(group_mass[g])/family_means[g.split('-')[0]] for g in keys]
        for factor in ('storage','tank','power_density','efficiency','cooling','cruise_fraction'):
            sensitivity.append({'chain':chain,'factor':factor,'group_correlation':correlation([factors[g][factor] for g in keys],outcome),
                                'groups':len(keys),'caveat':'Descriptive association in correlated synthetic design, not independent causal attribution; includes infeasible sized systems.'})
    condition_counts=Counter()
    for row in ledger['rows']:
        for c in row.get('result',{}).get('constraints',[]):condition_counts[c]+=1
    return {'stage':stage,'scheduled':ledger['scheduled'],'attempted':ledger['attempted'],'counts':ledger['counts'],
            'independent_synthetic_groups':len({c['group'] for c in cases}),'scenario_count':len(cases),
            'arm_counts':dict(counts),'constraint_counts':dict(condition_counts),
            'H1':{'outcome':'supported as boundary-accounting sensitivity' if reversals else 'not supported in sampled fixtures',
                  'rank_reversal_pair_count':len(reversals),'rank_reversal_case_count':len({r['scenario'] for r in reversals}),
                  'scheduled_cases':len(cases),'denominator':'All sized baseline pairs, including infeasible systems; not an operational ranking'},
            'H2':{'outcome':h2_result,'paired_cases':sum(len(v) for v in groups.values()),'scheduled_cases':len(cases),
                  'fixed_conditional_cases':fc_fixed_coverage,'grid_conditional_cases':fc_grid_coverage,'effect':h2},
            'H3':{'outcome':'conditional taxonomy supported; empirical hypothesis inconclusive',
                  'reason':'SAF shares engine cards by construction; no selected approved blend/engine or measured engineering-change data.'},
            'frontiers':frontiers,'paired_buffer_comparisons':comparisons,'boundary_rank_reversals':reversals,
            'break_even_intervals':breaks,'technology_thresholds':thresholds,'sensitivity':sensitivity,
            'limitations':['No measured aircraft, calibrated component curve, LCA, price forecast or certification evidence.',
                           'Main includes unseen synthetic profile shape; no trained surrogate, independent empirical holdout or physical validation.']}


def figure(analysis):
    pts=next((f for f in analysis['frontiers'] if len(f['points'])>1),analysis['frontiers'][0])
    points=pts['points'];maxx=max((p['mass_kg'] for p in points),default=1);maxy=max((p['source_J']/3.6e6 for p in points),default=1)
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="440" viewBox="0 0 1000 440">',
           '<rect width="1000" height="440" fill="white"/>',
           '<text x="30" y="25" font-size="17">AE-03 conditional synthetic mass–source-energy frontier</text>',
           f'<text x="30" y="48" font-size="12">{pts["scenario"]}; fixture only, aircraft feasibility unknown</text>',
           '<path d="M 80 70 V 365 H 700" fill="none" stroke="black"/>',
           '<text x="280" y="420">Installed system mass (kg)</text>',
           '<text x="12" y="65">Source (kWh)</text>']
    for p in points:
        x=80+530*p['mass_kg']/maxx;y=365-270*(p['source_J']/3.6e6)/maxy
        lines += [f'<circle cx="{x:.3f}" cy="{y:.3f}" r="5" fill="#075985"/>',
                  f'<text x="{x+8:.3f}" y="{y-8:.3f}" font-size="12">{p["chain"]}: {p["mass_kg"]:.1f} kg, {p["source_J"]/3.6e6:.1f} kWh</text>']
    lines.append('</svg>')
    return '\n'.join(lines)+'\n'


def table(analysis):
    out=io.StringIO();writer=csv.writer(out,lineterminator='\n')
    writer.writerow(['arm','scheduled','conditional','infeasible','unsupported','error','unattempted'])
    for arm,c in sorted(analysis['arm_counts'].items()):
        writer.writerow([arm,sum(c.values()),*(c.get(k,0) for k in ('conditional','infeasible','unsupported','error','unattempted'))])
    return out.getvalue()


def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=('pilot','main'));p.add_argument('--check',action='store_true');a=p.parse_args()
    result=analyze(a.stage)
    if a.check:
        compare(read(f'results/{a.stage}-v2/analysis.json'),result)
        assert (ROOT/f'reports/{a.stage}-v2-frontier.svg').read_text()==figure(result)
        assert (ROOT/f'reports/{a.stage}-v2-counts.csv').read_text()==table(result)
    else:
        write(f'results/{a.stage}-v2/analysis.json',result)
        (ROOT/'reports').mkdir(exist_ok=True)
        (ROOT/f'reports/{a.stage}-v2-frontier.svg').write_text(figure(result))
        (ROOT/f'reports/{a.stage}-v2-counts.csv').write_text(table(result))
    print(json.dumps({k:result[k] for k in ('stage','scheduled','counts','H1','H2','H3')}))


if __name__=='__main__':main()
