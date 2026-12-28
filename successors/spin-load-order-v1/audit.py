"""Integer interval-order audit and separate polynomial counterexample checks."""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction as Q
import json

import record


def atom(text):
    value = Decimal(text)
    if not value.is_finite():
        raise ValueError('finite decimal required')
    sign, digits, power = value.as_tuple()
    integer = int(''.join(map(str, digits))) * (-1 if sign else 1)
    return (integer*10**power, 1) if power >= 0 else (integer, 10**(-power))


def subtract(a, b):
    x, y = atom(a), atom(b)
    return x[0]*y[1]-y[0]*x[1], x[1]*y[1]


def same_rational(text, pair):
    values = text.split('/')
    n, d = int(values[0]), int(values[1]) if len(values) == 2 else 1
    return d > 0 and n*pair[1] == pair[0]*d


def polynomial(poly, x):
    result = Q(0)
    for c in reversed(poly):
        result = result*x+c
    return result


def boole(poly, low, high):
    values = [polynomial(poly, low+(high-low)*Q(i, 4)) for i in range(5)]
    return (high-low)*sum(w*v for w, v in zip([7,32,12,32,7], values))/90


def audit(pin, study_sha, supplied=None):
    p = record.checked(pin)
    if record.sha(record.HERE/'results/study.json') != study_sha:
        raise ValueError('external study differs')
    r = record.load(record.HERE/'results/study.json') if supplied is None else supplied
    if (r['version'] != record.VERSION or r['freeze_sha256'] != pin or r['status'] != 'PASS_WRITTEN_THEOREM_AND_REUSED_INTERVALS'
            or r['new_continuum_solves'] != 0 or r['new_spinning_optimum_values_evaluated'] is not False
            or r['new_measurements'] != 0 or r['physical_validation'] is not False or r['formal_proof_checker'] is not False
            or r['native_or_consumer_admission'] is not False or r['operating_authority'] != 'none' or r['limits'] != p['limits']):
        raise ValueError('theorem/evidence boundary differs')
    raw = json.loads((record.OWNER/p['source_spanwise_path']).read_bytes(), parse_float=Decimal)
    hypotheses = r['prestress_hypotheses']
    if len(hypotheses) != 8:
        raise ValueError('source hypothesis closure differs')
    cells = points = 0
    for source, h in zip(raw['rows'], hypotheses, strict=True):
        inp, result = source['input'], source['result']
        origin = Q(inp['segments'][0]['r_inner_m'])
        materials = {m['material_id']: m for m in result['materials']}
        if (h['case'] != source['case'] or h['inherited_domain_status'] != result['status']
                or h['physical_model_qualified'] is not False or Q(h['root_radius_m']) != origin
                or len(h['cells']) != len(inp['segments'])):
            raise ValueError('source hypothesis/domain differs')
        for i, (cell, s) in enumerate(zip(h['cells'], inp['segments'], strict=True)):
            a, b = Q(s['r_inner_m']), Q(s['r_outer_m'])
            mat = materials[s['material_id']]
            mass = Q(mat['density_kg_m3'])*Q(s['chord_m'])*Q(s['thickness_m'])
            EI = Q(mat['youngs_modulus_Pa'])*Q(s['chord_m'])*Q(s['thickness_m'])**3/12
            coefficients = list(map(Q, cell['N_over_Omega2_local_coefficients']))
            if (Q(cell['a_m']) != a-origin or Q(cell['b_m']) != b-origin or Q(cell['EI_N_m2']) != EI
                    or Q(cell['mass_per_length_kg_m']) != mass or len(coefficients) != 3 or EI <= 0 or mass <= 0):
                raise ValueError('source stiffness/mass/cell differs')
            for x in [a, (a+b)/2, b]:
                total = Q(0)
                for out in inp['segments'][i:]:
                    rho = Q(materials[out['material_id']]['density_kg_m3'])
                    line_mass = rho*Q(out['chord_m'])*Q(out['thickness_m'])
                    total += line_mass*(Q(out['r_outer_m'])**2-max(x,Q(out['r_inner_m']))**2)/2
                if polynomial(coefficients, x-a) != total or total < 0:
                    raise ValueError('quadratic centrifugal identity differs')
                points += 1
            if coefficients[1] > 0 or coefficients[1]+2*coefficients[2]*(b-a) > 0:
                raise ValueError('monotonicity hypothesis failed')
            cells += 1
    source_slots = record.load(record.OWNER/p['source_load_shape_path'])['slots']
    if len(r['source_load_class_transport']) != 40 or len(source_slots) != 40:
        raise ValueError('source load classes differ')
    for i, (source, transferred) in enumerate(zip(source_slots, r['source_load_class_transport'], strict=True)):
        expected = {'source_slot': i, 'case': source['case'], 'cap_ratio': source['cap_ratio'], 'source_status': source['status'],
            'inherited_domain_status': source['inherited_domain_status'], 'new_spinning_endpoint_values_evaluated': False,
            'consequence': 'INFEASIBLE_CLASS_UNCHANGED' if source['status'].startswith('INFEASIBLE') else 'EXTREMIZER_FORM_PRESERVED_ALL_FINITE_OMEGA'}
        if transferred != expected:
            raise ValueError('extremizer transport boundary differs')
    old = record.load(record.OWNER/p['source_continuum_path'])
    refs = {x['case_id']: x for x in old['continuum_references']}
    index = 0
    counts = Counter()
    if len(r['source_interval_comparisons']) != 786:
        raise ValueError('whole interval matrix differs')
    for shape in p['shapes']:
        for low, high in p['speed_pairs_rpm']:
            slow, fast = [refs[f'nasa6061-{shape}-rpm{s}'] for s in (low, high)]
            slots = [(j, f, slow['nodes'][j][f], fast['nodes'][j][f]) for j in range(65) for f in p['quantities']]
            slots.append((0,'root_bending_moment_N_m',slow['root_bending_moment_N_m'],fast['root_bending_moment_N_m']))
            for j, f, a, b in slots:
                row = r['source_interval_comparisons'][index]
                lo, hi = subtract(a[0], b[1]), subtract(a[1], b[0])
                status = 'EXACT_EQUALITY' if lo[0] == hi[0] == 0 else 'STRICT_ORDER' if lo[0] > 0 else 'CONTRARY_INTERVAL' if hi[0] < 0 else 'UNRESOLVED_OVERLAP'
                if (row['shape'] != shape or row['slow_rpm'] != low or row['fast_rpm'] != high or row['quantity'] != f
                        or row['node_index'] != j or row['radius_m'] != slow['nodes'][j]['radius_m']
                        or row['slow_interval'] != a or row['fast_interval'] != b or row['status'] != status
                        or not same_rational(row['slow_minus_fast'][0], lo) or not same_rational(row['slow_minus_fast'][1], hi)):
                    raise ValueError('independent integer interval order differs')
                counts[status] += 1
                index += 1
    c = r['increasing_tension_counterexample']
    w = [Q(0),Q(0),Q(1,5),Q(-1,6),Q(1,20)]
    expected = {'N_rational_denominator': [Q(4),Q(-5),Q(2)], 'unit_slope_coefficients': [Q(0),Q(2,5),Q(-1,2),Q(1,5)], 'unit_influence_coefficients': w}
    if any(list(map(Q,c[k])) != v for k,v in expected.items()) or Q(c['N_rational_numerator']) != 12 or Q(c['EI']) != 1:
        raise ValueError('manufactured equation differs')
    center = [(Q(19,24),Q(7,8))]
    split = [(Q(35,48),Q(37,48)),(Q(43,48),Q(45,48))]
    if ([[Q(v) for v in pair] for pair in c['central_bands']] != [list(v) for v in center]
            or [[Q(v) for v in pair] for pair in c['split_bands']] != [list(v) for v in split] or Q(c['cap']) != 12):
        raise ValueError('ordinary density supports differ')
    values = [12*sum(boole(w,a,b) for a,b in bands) for bands in (center,split)]
    if (Q(c['central_displacement']) != values[0] or Q(c['split_displacement']) != values[1]
            or Q(c['split_minus_central']) != values[1]-values[0] or not values[1] < values[0]
            or Q(c['force']) != 1 or Q(c['root_moment']) != Q(5,6)
            or c['ordinary_integrable_densities'] is not True or c['same_cap_force_moment'] is not True or c['measured_data'] is not False):
        raise ValueError('independent ordinary-density counterexample differs')
    expected_counts = {'source_cases':8,'prestress_cells':cells,'source_load_classes':40,'reused_continuum_cases':6,
        'profile_order_slots':780,'root_moment_order_slots':6,'order_status_counts':dict(counts),'inherited_outside_domain_cases':3}
    if r['counts'] != expected_counts:
        raise ValueError('whole counts differ')
    return {'version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_sha,'status':'PASS',
        'integer_interval_order_comparisons':index,'source_prestress_cells':cells,'quadratic_identity_points':points,
        'source_load_classes':40,'counterexample_Boole_integrals':3,'order_status_counts':dict(counts),
        'primary_science_or_source_parser_imported':False,'shared_written_theorem_sources_and_IO':True,
        'formal_proof_checker':False,'physical_validation':False}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['capture','replay'])
    p.add_argument('--freeze-sha256',required=True)
    p.add_argument('--study-sha256',required=True)
    p.add_argument('--audit-sha256')
    a=p.parse_args()
    if a.mode=='capture':
        record.checked(a.freeze_sha256)
        record.exclusive(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    result=audit(a.freeze_sha256,a.study_sha256)
    path=record.HERE/'results/audit.json'
    if a.mode=='capture':
        record.exclusive(path,result)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(result):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path)}))


if __name__=='__main__':
    main()
