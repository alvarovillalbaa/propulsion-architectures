"""Exact factored-time readback, full tables and conservative displays."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/forced-approach-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record

FREEZE = 'f32822434159d9edca4079f4695fec404bd6a69e03cedc185695c8b16471307c'
STUDY = 'af954d792290036b490cd3062cd1be57eb751471f2e6fe919725d229ac4e51b4'
AUDIT = '33d7da3a4eea10394fd3eb92b4f301823a3f32bc5482b0dd3fc4fc7d77b19df0'


def accepted():
    record.checked(FREEZE)
    for n, v in [('study.json', STUDY), ('audit.json', AUDIT)]:
        assert record.sha(STAGE/'results'/n) == v
    s, a = [record.load(STAGE/'results'/n) for n in ['study.json', 'audit.json']]
    assert s['status'] == a['status'] == 'PASS' and a['study_sha256'] == STUDY and s['counts'] == a['counts']
    return s, a


def time_of(certificate, family):
    if certificate['status'] == 'INSTANT_ENERGY_NONINCREASE_BOUND':
        return Q(0)
    if certificate['status'] != 'SUFFICIENT_ALL_FUTURE_BOUND':
        return None
    i = certificate['candidate_index']
    return Q(certificate['integer_exponents'][i])/Q(family['candidates'][i]['energy_rate_s_minus1'])


def display(x, upper=False):
    value = Q(x)*10**6
    k = value.__ceil__() if upper else value.__floor__()
    return str(k//10**6)+'.'+str(k%10**6).zfill(6)


def table(rows):
    f = io.StringIO(newline='')
    writer = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(record.pack(rows))
    return f.getvalue().encode()


def analyze():
    s, a = accepted()
    k, e, b = record.parents()
    target_rows = []
    for t in s['targets']:
        family = e['families'][s['jobs'][t['job_id']]['family_id']]
        row = {n: t[n] for n in ['target_id', 'job_id', 'budget', 'quasistatic_margin']}
        for lane in ['periodic', 'quasistatic']:
            c = t[lane]
            row.update({lane+'_status': c['status'], lane+'_candidate_index': c['candidate_index'], lane+'_horizon_s': time_of(c, family)})
            row.update({lane+'_exponent_'+str(i): c['integer_exponents'][i] if c['integer_exponents'] else None for i in range(3)})
        target_rows.append(row)
    role_rows = [{**role, **{lane+'_status': s['targets'][role['target_id']][lane]['status'] for lane in ['periodic', 'quasistatic']}} for role in s['roles']]
    payloads = {'forced-approach-'+n+'.csv': table(rows) for n, rows in [
        ('jobs', s['jobs']), ('targets', target_rows), ('views', s['views']), ('roles', role_rows)]}
    metadata = {}
    for n, raw in payloads.items():
        rows = list(csv.DictReader(io.StringIO(raw.decode())))
        metadata[n] = {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(rows), 'cells': sum(len(x) for x in rows)}
    groups = []
    for budget in ['1/100', '1/20', '1/10']:
        roles = [r for r in s['roles'] if s['targets'][r['target_id']]['budget'] == budget]
        out = {'budget': budget, 'view_roles': len(roles)}
        for lane in ['periodic', 'quasistatic']:
            ts = [Q(target_rows[r['target_id']][lane+'_horizon_s']) for r in roles if target_rows[r['target_id']][lane+'_horizon_s'] is not None]
            out[lane] = {'certified_view_roles': len(ts), 'horizon_range_display_s': [display(min(ts)), display(max(ts), True)] if ts else None,
                'minimum_sufficient_horizon_s': str(min(ts)) if ts else None, 'maximum_sufficient_horizon_s': str(max(ts)) if ts else None}
        groups.append(out)
    domains = {domain: {lane: dict(Counter(s['targets'][r['target_id']][lane]['status'] for r in s['roles'] if r['inherited_domain_status'] == domain))
        for lane in ['periodic', 'quasistatic']} for domain in sorted({r['inherited_domain_status'] for r in s['roles']})}
    transfer = Counter((r['parent_status'], s['targets'][r['target_id']]['quasistatic']['status']) for r in s['roles'])
    lineage = {'version': record.VERSION, 'bindings': [{'path': 'successors/'+stage+'/'+n, 'sha256': pin}
        for stage, pins in record.PINS.items() for n, pin in pins.items()], 'physical_validation': False, 'new_measurements': 0}
    for binding in lineage['bindings']:
        assert record.sha(record.child(OWNER, binding['path'])) == binding['sha256']
    summary = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': s['counts'], 'CSV': metadata, 'budget_groups': groups, 'inherited_domains': domains,
        'steady_to_quasistatic_transfers': [{'parent_status': key[0], 'new_method_status': key[1], 'view_roles': n} for key, n in sorted(transfer.items())],
        'inherited_Lyapunov_witnesses_rechecked': a['inherited_Lyapunov_witnesses_rechecked'],
        'range_semantics': 'Min/max of conservative sufficient horizons across source roles,not uncertainty or actual minimum settling times.',
        'normalization': 'Constant nonzero static-displacement K-energy-norm amplitude;not instantaneous relative error or RMS.',
        'physical_validation': False, 'optimal_or_physical_times_identified': False, 'native_or_consumer_admission': False}
    return summary, payloads, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    r, bodies, lineage = analyze()
    bodies.update({'forced-approach-analysis.json': record.encoded(r), 'forced-approach-lineage.json': record.encoded(lineage)})
    for n, raw in bodies.items():
        if args.check:
            assert (OUT/n).read_bytes() == raw, n
        else:
            with (OUT/n).open('xb') as f:
                f.write(raw)
    print(record.encoded({'status': 'PASS', 'counts': r['counts'], 'CSV': r['CSV']}).decode(), end='')
