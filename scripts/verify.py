"""Inspect frozen provenance, complete denominators and all ledger identities."""
from collections import Counter
from decimal import Decimal
import json
from common import bindings, read, sha


def check():
    attempts=0;max_energy=0.;max_mass=0.
    stages={}
    for stage in ('pilot','main'):
        p=read(f'experiments/{stage}-v2-protocol.json');cases=read(p['input_path']);ledger=read(f'results/{stage}-v2/study.json.gz')
        assert p['source_bindings']==bindings()
        assert p['input_sha256']==sha(p['input_path'])
        assert ledger['protocol_sha256']==sha(f'experiments/{stage}-v2-protocol.json')
        assert ledger['scheduled']==p['scheduled_attempts']==len(cases)*34==len(ledger['rows'])
        assert ledger['counts']==dict(Counter(r['status'] for r in ledger['rows']))
        assert sum(ledger['counts'].values())==ledger['scheduled']
        assert ledger['counts'].get('error',0)==ledger['counts'].get('unattempted',0)==0
        case_ids={c['mission']['id'] for c in cases}
        assert set(r['scenario'] for r in ledger['rows'])==case_ids
        for case in case_ids:
            rows=[r for r in ledger['rows'] if r['scenario']==case]
            assert len(rows)==34
            assert len({(r['chain'],r['maturity'],r['ablation'],r['fc_fraction']) for r in rows})==34
        for row in ledger['rows']:
            if 'result' not in row:continue
            r=row['result'];attempts+=1
            if r['status']=='unsupported':continue
            assert r['global_aircraft_feasibility']=='unknown'
            e=r['energy'];D=lambda key:Decimal(str(e[key]))
            lhs=D('carrier_withdrawn_J')+D('buffer_withdrawn_J')
            rhs=D('shaft_J')+D('storage_lost_J')+D('exhaust_J')+D('rejected_J')+D('thermal_change_J')
            error=float(abs(lhs-rhs)/max(Decimal(1),lhs));max_energy=max(max_energy,error)
            mass=sum(Decimal(str(x)) for x in r['mass_ledger_kg'].values())
            mass_error=float(abs(mass-Decimal(str(r['installed_mass_kg'])))/max(Decimal(1),mass));max_mass=max(max_mass,mass_error)
            assert error<=1e-12 and mass_error<=1e-12
            assert r['energy']['reserve_shaft_J']>0
        stages[stage]={'groups':p['groups'],'cases':p['cases'],'scheduled':p['scheduled_attempts'],'counts':ledger['counts']}
    pilot={c['group'] for c in read('experiments/pilot-v2-missions.json.gz')}
    main={c['group'] for c in read('experiments/main-v2-missions.json.gz')}
    assert not pilot & main
    old={c['group'] for stage in ('pilot','main') for c in read(f'experiments/{stage}-missions.json.gz')}
    assert not (pilot|main)&old
    preservation=read('docs/results/2026/11-04/v1-preservation.json')
    assert preservation['sha256']==sha(preservation['source_archive'])
    assert preservation['original_main_ledger_sha256']==sha('results/main/study.json.gz')
    diagnostics=read('validation/diagnostics-v2.json')
    assert diagnostics['maximum_refinement_energy_error']<=.01
    # Export integrity is independently checked even without optional jsonschema.
    from common import ROOT
    for path in (ROOT/'results/contracts-v2').glob('*.artifact.json'):
        artifact=read(path);assert artifact['payload_sha256']==sha(artifact['payload_path'])
        payload=(ROOT/artifact['payload_path']).resolve();assert payload.is_relative_to(ROOT)
    return {'stages':stages,'all_sizing_ledgers_accounted':attempts,
            'maximum_integrated_energy_residual':max_energy,'maximum_mass_sum_residual':max_mass,
            'disjoint_pilot_main':True,'physical_validation':False,'fresh_installation':False}


if __name__=='__main__':print(json.dumps(check()))
