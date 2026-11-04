"""Freeze before outcomes; complete finite paired synthetic study and replay."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import json
import random
import subprocess
import time

from common import ROOT, bindings, compare, read, sha, write
from propulsion_architectures import evaluate
from propulsion_architectures.model import ABLATIONS, CHAINS


def scenarios(stage):
    worlds = range(2,4) if stage == 'pilot' else range(200,208)
    rows = []
    for family in ('light','regional'):
        base = read('reference_missions/'+family+'.json')
        for world in worlds:
            rng = random.Random(world + (10000 if family == 'regional' else 0))
            z = rng.uniform(-1,1)
            factors = {'storage': 1+.15*z, 'power_density': 1+.15*z,
                       'efficiency': 1-.03*z, 'cooling': 1-.1*z,
                       'tank': rng.uniform(.75,1.25), 'cruise_fraction': rng.uniform(.45,.75)}
            group = family+'-w'+str(world)
            for duration in ((.7,1.3) if stage=='pilot' else (.5,1.,1.5)):
                for ambient in ((278.15,) if stage=='pilot' else (263.15,313.15)):
                    m = deepcopy(base)
                    m['id'] = f'{group}-d{duration}-T{ambient}'
                    peak = m['segments'][0]['shaft_W'][0]
                    m['segments'][2]['shaft_W'] = [peak*factors['cruise_fraction']]*2
                    m['segments'][2]['duration_s'] *= duration
                    m['range_m'] *= duration
                    # Hold out an entire profile shape as well as independent draws.
                    if stage=='main': m['segments'][1]['shaft_W']=[peak*.8,peak*.5]
                    for s in m['segments']:s['temperature_K']=ambient
                    rows.append({'group':group,'world':world,'family':family,'duration_factor':duration,
                                 'ambient_K':ambient,'factors':factors,'mission':m})
    return rows


def transformed(card, factors, maturity='common'):
    c=deepcopy(card)
    c['carrier']['energy_J_kg'] *= factors['storage']
    c['carrier']['tank_kg_per_kg'] *= factors['tank']
    c['thermal']['rejection_W_kg'] *= factors['cooling']
    for comp in c['components'].values():comp['W_kg'] *= factors['power_density']
    for key, m in c['efficiency_maps'].items():
        if key not in ('propulsive','transmission'):
            for p in m['points']+m['heldout']:p[1] *= factors['efficiency']
    if maturity=='speculative':
        c['carrier']['energy_J_kg'] *= 1.5
        for comp in c['components'].values():comp['W_kg'] *= 1.3
        c['thermal']['rejection_W_kg'] *= .85
        for key in ('converter','discharge'):
            if key in c['efficiency_maps']:
                for p in c['efficiency_maps'][key]['points']+c['efficiency_maps'][key]['heldout']:p[1] *= .97
    return c


def schedule(cases):
    for case in cases:
        for chain in CHAINS:
            for ablation in ABLATIONS:
                yield case,chain,'common',ablation,.6
            yield case,chain,'speculative','none',.6
        for fraction in (.4,.6,.8,1.):
            yield case,'hydrogen_fc','common','grid',fraction


def freeze(stage):
    path=f'experiments/{stage}-v2-protocol.json'
    if (ROOT/path).exists():raise ValueError('Protocol already exists; create a new version')
    cases=scenarios(stage)
    write(f'experiments/{stage}-v2-missions.json.gz',cases)
    p={'id':f'ae03-{stage}-v2','stage':stage,'frozen_at':datetime.now(timezone.utc).isoformat(),
       'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
       'source_bindings':bindings(),'input_path':f'experiments/{stage}-v2-missions.json.gz',
       'input_sha256':sha(f'experiments/{stage}-v2-missions.json.gz'),
       'supersedes':{'protocol':f'ae03-{stage}-v1','source_archive':'experiments/history/v1-source.tar.gz','archive_sha256':sha('experiments/history/v1-source.tar.gz'),
                     'reason':'Correct instantaneous ramp-start buffer peak rating; preserve v1 outcomes and rerun disjoint worlds.'},
       'hypotheses':{
           'H1':'At least one matched installed-mass rank reversal after full versus carrier-only boundary; descriptive finite-fixture endpoint including infeasible sized systems.',
           'H2':'Optimized FC rating grid reduces conditional mass by at least 2% versus fixed 0.6 without reducing feasible coverage; equal-weight group effects, 95% whole-group bootstrap.',
           'H3':'Conditional SAF leaves engine components unchanged; empirical compatibility/engineering-change count inconclusive without selected engine/fuel.'},
       'primary_outcomes':['rank_reversal_count','paired_FC_mass_reduction_percent'],
       'analysis':'Complete denominators first; mass-energy Pareto per matched mission; paired effect aggregated within group then equally across groups; 2000 seeded bootstrap draws; H1 descriptive, H2 sole inferential endpoint, H3 taxonomy conditional only.',
       'independent_unit':'Synthetic family/world; time samples, temperatures and durations nested. No physical population inference.',
       'groups':len({c['group'] for c in cases}),'cases':len(cases),'scheduled_attempts':len(cases)*34,
       'split':'v2 pilot worlds 2..3, original climb shape; main worlds 200..207, unseen climb shape and ambient/duration grid. Disjoint from v1. No training or surrogate fitting.',
       'sample_size':'Finite sensitivity enumeration, not powered empirical study. Pilot estimates conditional H2 variation; budget caps at 16 synthetic groups. 2% threshold is a software scenario decision, not aviation accuracy.',
       'missing_policy':'Retain infeasible, unsupported, errors and unattempted; complete-pair estimates are conditional with coverage beside them; no retries or replacing cases.',
       'tolerances':{'analytic_mass_energy_relative':.001,'transient_energy_step_refinement_relative':.01,'conservation_relative':1e-12,'cross_interpreter_float_relative':2e-12},
       'budget':{'wall_seconds':120,'maximum_attempts':len(cases)*34,'provider_calls':0,'spend_EUR':0,'step_s':30},
       'stopping_rule':'Exhaust matrix, preserve every attempt; stop on 120 s budget and retain remaining unattempted.',
       'evidence_class':'synthetic_fixture','human_review':'deferred_by_user',
       'limitations':['No empirical validation, aircraft feedback, emissions, costs, fuel approval, certification or production qualification.']}
    if stage=='main':
        pilot=read('results/pilot-v2/analysis.json')
        p['pilot_design_basis']={'analysis_sha256':sha('results/pilot-v2/analysis.json'),
                                 'conditional_H2':pilot['H2'],'decision':'Exhaust bounded sensitivity grid; do not infer empirical statistical power.'}
    write(path,p)
    print(json.dumps({'protocol':p['id'],'sha256':sha(path),'cases':len(cases),'scheduled':p['scheduled_attempts']}))


def run(stage):
    p=read(f'experiments/{stage}-v2-protocol.json')
    assert p['source_bindings']==bindings(),'Frozen source drift: use a new protocol'
    assert p['input_sha256']==sha(p['input_path']),'Frozen input drift'
    cases=read(p['input_path']);rows=[];start=time.perf_counter()
    for case,chain,maturity,ablation,fraction in schedule(cases):
        identity={'scenario':case['mission']['id'],'group':case['group'],'family':case['family'],
                  'chain':chain,'maturity':maturity,'ablation':ablation,'fc_fraction':fraction}
        if time.perf_counter()-start > p['budget']['wall_seconds']:
            rows.append(dict(identity,status='unattempted',reason='wall budget'));continue
        c=transformed(read('component_cards/'+chain+'.json'),case['factors'],maturity)
        try:
            result=evaluate(case['mission'],c,step_s=p['budget']['step_s'],fc_fraction=fraction,
                            ablation='none' if ablation=='grid' else ablation)
            rows.append(dict(identity,result=result,status=result['status']))
        except Exception as exc:
            rows.append(dict(identity,status='error',reason=type(exc).__name__+': '+str(exc)))
    counts=Counter(r['status'] for r in rows)
    assert len(rows)==p['scheduled_attempts']
    return {'protocol_id':p['id'],'protocol_sha256':sha(f'experiments/{stage}-v2-protocol.json'),
            'counts':dict(counts),'scheduled':len(rows),'attempted':len(rows)-counts['unattempted'],
            'rows':rows}


def execute(stage):
    if (ROOT/f'results/{stage}-v2/study.json.gz').exists():raise ValueError('Outcome exists; use replay or new protocol')
    start=datetime.now(timezone.utc);wall=time.perf_counter();cpu=time.process_time()
    result=run(stage)
    write(f'results/{stage}-v2/study.json.gz',result)
    write(f'results/{stage}-v2/execution.json',{'start':start.isoformat(),'end':datetime.now(timezone.utc).isoformat(),
          'wall_s':time.perf_counter()-wall,'cpu_s':time.process_time()-cpu,'provider_calls':0,'purchased_spend_EUR':0,
          'scheduled':result['scheduled'],'attempted':result['attempted'],'counts':result['counts'],
          'ledger_sha256':sha(f'results/{stage}-v2/study.json.gz')})
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('freeze','run','replay'));p.add_argument('stage',choices=('pilot','main'))
    a=p.parse_args()
    if a.command=='freeze':freeze(a.stage)
    elif a.command=='run':execute(a.stage)
    else:
        actual=run(a.stage);compare(read(f'results/{a.stage}-v2/study.json.gz'),actual)
        print(json.dumps({'replay':a.stage,'scheduled':actual['scheduled'],'counts':actual['counts'],'status':'PASS'}))
