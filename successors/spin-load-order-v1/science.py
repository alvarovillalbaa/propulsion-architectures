"""Exact source hypotheses and an increasing-tension counterexample."""
from fractions import Fraction as Q


def multiply(a, b):
    out = [Q(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def at(poly, x):
    return sum(c*x**j for j, c in enumerate(poly))


def integral(poly, a, b):
    return sum(c*(b**(j+1)-a**(j+1))/(j+1) for j, c in enumerate(poly))


def stress_hypotheses(row):
    inp, result = row['input'], row['result']
    materials = {m['material_id']: m for m in result['materials']}
    origin = Q(inp['segments'][0]['r_inner_m'])
    if origin < 0:
        raise ValueError('nonnegative radial root required')
    outboard, cells = Q(0), []
    for s in reversed(inp['segments']):
        a, b = Q(s['r_inner_m'])-origin, Q(s['r_outer_m'])-origin
        area = Q(s['chord_m'])*Q(s['thickness_m'])
        m = materials[s['material_id']]
        EI = Q(m['youngs_modulus_Pa'])*area*Q(s['thickness_m'])**2/12
        mass = Q(m['density_kg_m3'])*area
        if min(area, mass, EI, b-a) <= 0:
            raise ValueError('positive section and material required')
        poly = [outboard+mass*((origin+b)**2-(origin+a)**2)/2, -mass*(origin+a), -mass/2]
        if at(poly, b-a) != outboard or poly[1] > 0 or poly[1]+2*poly[2]*(b-a) > 0:
            raise ValueError('nonincreasing nonnegative centrifugal coefficient differs')
        cells.append({'a_m': a, 'b_m': b, 'EI_N_m2': EI, 'mass_per_length_kg_m': mass,
            'N_over_Omega2_local_coefficients': poly})
        outboard = poly[0]
    cells.reverse()
    for left, right in zip(cells, cells[1:]):
        if left['b_m'] != right['a_m'] or at(left['N_over_Omega2_local_coefficients'], left['b_m']-left['a_m']) != right['N_over_Omega2_local_coefficients'][0]:
            raise ValueError('prestress continuity differs')
    return {'case': row['case'], 'inherited_domain_status': result['status'], 'root_radius_m': origin,
        'cells': cells, 'theorem_hypotheses': 'POSITIVE_EI_CONTINUOUS_NONNEGATIVE_NONINCREASING_N',
        'angular_speed_domain': 'every_finite_real_Omega;N_scales_with_Omega_squared',
        'physical_model_qualified': False}


def counterexample():
    # EI=1, u=w'=s*(4-5s+2s^2)/10, N=12/(4-5s+2s^2).
    denominator = [Q(4), Q(-5), Q(2)]
    u = [Q(0), Q(2, 5), Q(-1, 2), Q(1, 5)]
    upp_plus_one = [Q(0), Q(6, 5)]
    if multiply(denominator, upp_plus_one) != [12*c for c in u]:
        raise ValueError('manufactured slope equation identity differs')
    w = [Q(0), Q(0), Q(1, 5), Q(-1, 6), Q(1, 20)]
    cap, mu, ell = Q(12), Q(5, 6), Q(1, 12)
    central = [(mu-ell/2, mu+ell/2)]
    split = [(Q(35, 48), Q(37, 48)), (Q(43, 48), Q(45, 48))]
    def evaluate(bands):
        force = cap*sum(b-a for a, b in bands)
        moment = cap*sum((b*b-a*a)/2 for a, b in bands)
        y = cap*sum(integral(w, a, b) for a, b in bands)
        return force, moment, y
    a, b = evaluate(central), evaluate(split)
    if a[:2] != b[:2] or a[:2] != (Q(1), mu) or not b[2] < a[2]:
        raise ValueError('ordinary-density counterexample differs')
    return {'EI': Q(1), 'N_rational_numerator': Q(12), 'N_rational_denominator': denominator,
        'unit_slope_coefficients': u, 'unit_influence_coefficients': w,
        'N_increasing_certificate': 'Nprime=12*(5-4s)/(4-5s+2s^2)^2>0on[0,1];denominator>=1',
        'influence_nonconvex_certificate': 'wsecond=(1-s)*(2-3s)/5<0on(2/3,1)',
        'cap': cap, 'force': a[0], 'root_moment': a[1], 'central_bands': central, 'split_bands': split,
        'central_displacement': a[2], 'split_displacement': b[2], 'split_minus_central': b[2]-a[2],
        'ordinary_integrable_densities': True, 'same_cap_force_moment': True,
        'consequence': 'nonnegative tension alone does not preserve the central-band minimum', 'measured_data': False}


def stringify(obj):
    if isinstance(obj, Q):
        return str(obj)
    if isinstance(obj, dict):
        return {k: stringify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [stringify(v) for v in obj]
    return obj
