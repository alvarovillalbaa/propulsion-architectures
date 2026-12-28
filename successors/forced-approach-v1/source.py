"""Complete old view/decision joins and frequency-only numerical deduplication."""
from fractions import Fraction as Q
import record


def inputs(p):
    k, e, b = record.parents()
    old = record.load(record.OWNER/'successors/kelvin-bending-v1/protocol.json')
    if p['amplitude_budgets'] != old['relative_energy_error_budgets']:
        raise ValueError('unchanged three source budgets')
    families = {(f['operator_id'], f['mass_card'], f['material_card']): f for f in e['families']}
    if len(families) != 204:
        raise ValueError('unique energy families')
    jobs, views, by = [], [], {}
    for row in k['rows']:
        key = (row['operator_id'], Q(row['forcing_squared_s_minus2']), row['mass_card'], row['material_card'])
        f = families[(key[0], key[2], key[3])]
        op = e['operators'][key[0]]
        if Q(row['continuum_squared_frequency_interval_s_minus2'][0]) != Q(op['L_s_minus2']) or any(row[n] != f[n] for n in ['alpha_interval_s_minus1', 'tau_interval_s']):
            raise ValueError('source frequency/energy-family join')
        worst = row['worst_squared_error_interval']
        upper = None if worst is None else Q(worst[1])
        if key not in by:
            by[key] = len(jobs)
            jobs.append({'job_id': len(jobs), 'operator_id': key[0], 'forcing_squared_s_minus2': key[1],
                'family_id': f['family_id'], 'steady_squared_norm_upper': upper})
        if jobs[by[key]]['steady_squared_norm_upper'] != upper or row['row_id'] != len(views):
            raise ValueError('lossless numeric deduplication')
        views.append({'parent_row_id': row['row_id'], 'job_id': by[key], 'source_row_sha256': record.digest(row),
            **{n: row[n] for n in ['query_id', 'case', 'rpm', 'forcing_order', 'inherited_domain_status']}})
    return k, e, b, jobs, views
