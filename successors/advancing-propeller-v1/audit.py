"""Independent parser, Decimal quadratic extrema and ideal-disk arithmetic."""
import argparse
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import record


def dec(q):
    q = Q(q); return D(q.numerator)/D(q.denominator)


def source(raw):
    lines = raw.decode('ascii').splitlines()
    assert 0 < len(raw) <= 65536 and lines[0].split() == ['J', 'CT', 'CP', 'eta']
    out = []
    for line_id, line in enumerate(lines[1:], 2):
        if not line.strip():
            assert not any(v.strip() for v in lines[line_id:]); continue
        words = line.split(); assert len(words) == 4
        values = []
        for word in words:
            plain = word.lstrip('+-'); left, sep, right = plain.partition('.')
            assert sep == '.' and left.isascii() and left.isdecimal() and right.isascii() and right.isdecimal()
            assert left == '0' or not left.startswith('0')
            values.append(Q(D(word)))
        assert values[0] >= 0 and (not out or values[0] > out[-1][2][0])
        out.append((line_id, words, values))
    assert 2 <= len(out) <= 512
    return out


def gauss_pi():
    with localcontext() as ctx:
        ctx.prec = 160; a = D(1); b = (D(1)/2).sqrt(); t = D(1)/4; p = D(1)
        for _ in range(9):
            z = (a+b)/2; b = (a*b).sqrt(); t -= p*(a-z)**2; a = z; p *= 2
        return (a+b)**2/(4*t)


def exact_box(words):
    out = []
    for word in words:
        v = Q(D(word)); half = Q(D(10)**D(D(word).as_tuple().exponent))/2
        out.append([v-half, v+half])
    return out


def verify_curve(raw, result, pi):
    rows = source(raw); assert len(result['rows']) == len(rows) and len(result['cells']) == len(rows)-1
    assert list(map(Q, result['J_support'])) == [rows[0][2][0], rows[-1][2][0]]
    propulsive = root_count = 0
    for (line, words, vals), obs in zip(rows, result['rows'], strict=True):
        assert obs['line'] == line and obs['lexemes'] == words and list(map(Q, obs['values'])) == vals
        j, ct, cp, ep = vals; eta = None if cp == 0 else j*ct/cp
        assert (None if obs['eta_from_printed_coefficients'] is None else Q(obs['eta_from_printed_coefficients'])) == eta
        assert (None if obs['eta_minus_published'] is None else Q(obs['eta_minus_published'])) == (None if eta is None else eta-ep)
        boxes = exact_box(words)
        if boxes[2][0] <= 0 <= boxes[2][1]: assert obs['rounding_eta_box'] is obs['rounding_compatible'] is None
        else:
            corners = [x*y/z for x in boxes[0] for y in boxes[1] for z in boxes[2]]
            rb = [min(corners), max(corners)]
            assert list(map(Q, obs['rounding_eta_box'])) == rb
            assert obs['rounding_compatible'] == (max(rb[0], boxes[3][0]) <= min(rb[1], boxes[3][1]))
        valid = j >= 0 and ct > 0 and cp > 0
        assert obs['regime'] == ('PROPULSIVE' if valid else 'OUTSIDE_POSITIVE_THRUST_POWER')
        if not valid:
            assert obs['ideal_CP'] is obs['CP_minus_ideal'] is None and obs['ideal_gap_status'] == 'NOT_APPLICABLE'; continue
        propulsive += 1
        with localcontext() as ctx:
            ctx.prec = 110; x, t, p = map(dec, (j, ct, cp)); ideal = t*(x+(x*x+8*t/pi).sqrt())/2
            l, h = map(Q, obs['ideal_CP']); assert 0 <= h-l < Q(1, 10**28)
            assert dec(l) <= ideal <= dec(h)
        gap = [cp-h, cp-l]; assert list(map(Q, obs['CP_minus_ideal'])) == gap
        assert obs['ideal_gap_status'] == ('POSITIVE' if gap[0] > 0 else 'NEGATIVE' if gap[1] < 0 else 'UNRESOLVED')
    global_values = []; all_candidates = []
    for idx, (left, right, cell) in enumerate(zip(rows, rows[1:], result['cells'], strict=False)):
        x0, t0, p0, _ = left[2]; x1, t1, p1, _ = right[2]
        a = (t1-t0)/(x1-x0); b = (t0*x1-t1*x0)/(x1-x0); c = (p1-p0)/(x1-x0); d = (p0*x1-p1*x0)/(x1-x0)
        assert list(map(Q, cell['coefficients'])) == [a, b, c, d]
        assert cell['source_lines'] == [left[0], right[0]] and list(map(Q, cell['source_J'])) == [x0, x1]
        if min(p0, p1) <= 0 or max(t0, t1) < 0:
            assert cell['status'] == ('EXCLUDED_NONPOSITIVE_POWER' if min(p0, p1) <= 0 else 'EXCLUDED_NEGATIVE_THRUST')
            assert cell['domain'] is None and cell['candidates'] == []; continue
        low, high = x0, x1
        if t0 < 0: low = x0-t0*(x1-x0)/(t1-t0)
        if t1 < 0: high = x0-t0*(x1-x0)/(t1-t0)
        assert cell['status'] == 'ADMITTED' and list(map(Q, cell['domain'])) == [low, high]
        candidates = cell['candidates']; assert 2 <= len(candidates) <= 3
        for obj, x, kind in zip(candidates[:2], (low, high), ('LEFT_ENDPOINT', 'RIGHT_ENDPOINT'), strict=True):
            v = x*(a*x+b)/(c*x+d)
            assert obj == {'kind': kind, 'J': [str(x)]*2, 'eta': [str(v)]*2}
        A, B, C = a*c, 2*a*d, b*d
        def f(x): return A*x*x+B*x+C
        with localcontext() as ctx:
            ctx.prec = 110; roots = []
            if A == 0:
                if B != 0: roots.append(-dec(C)/dec(B))
            elif B*B-4*A*C >= 0:
                z = dec(B*B-4*A*C).sqrt()
                roots += [(-dec(B)+s*z)/(2*dec(A)) for s in [-1, 1]]
            maxima = [x for x in roots if dec(low) < x < dec(high) and a < 0]
            assert len(maxima) <= 1 and len(candidates) == 2+len(maxima)
            for x in [dec(low), dec(high), *maxima]: global_values.append(x*(dec(a)*x+dec(b))/(dec(c)*x+dec(d)))
            if maxima:
                root_count += 1; obj = candidates[2]; l, h = map(Q, obj['J'])
                assert obj['kind'] == 'INTERIOR_MAXIMUM' and low <= l <= h <= high and h-l <= Q(1, 2**48)
                assert f(l) >= 0 >= f(h) and list(map(Q, obj['derivative_endpoints'])) == [f(l), f(h)]
                assert isinstance(obj['bisections'], int) and obj['bisections'] > 0
                if h != l: assert h-l == (high-low)/2**obj['bisections']
                assert dec(l)-D('1e-90') <= maxima[0] <= dec(h)+D('1e-90')
                # Rebuild the natural box by all independent affine corner combinations.
                corners = [x*t/p for x in [l, h] for t in [a*l+b, a*h+b] for p in [c*l+d, c*h+d]]
                assert list(map(Q, obj['eta'])) == [min(corners), max(corners)]
        all_candidates += [(idx, obj) for obj in candidates]
    peak = result['interpolant_peak']
    if not all_candidates: assert peak is None
    else:
        low = max(Q(v['eta'][0]) for _, v in all_candidates); high = max(Q(v['eta'][1]) for _, v in all_candidates)
        assert list(map(Q, peak['eta'])) == [low, high]
        assert peak['candidates'] == [{'cell': i, **v} for i, v in all_candidates if Q(v['eta'][1]) >= low]
        with localcontext() as ctx:
            ctx.prec = 110; v = max(global_values); assert dec(low)-D('1e-90') <= v <= dec(high)+D('1e-90')
        sample = max(vals[0]*vals[1]/vals[2] for _, _, vals in rows if vals[1] > 0 and vals[2] > 0)
        assert Q(peak['sampled_max_eta']) == sample and list(map(Q, peak['gain_over_sampled_max'])) == [low-sample, high-sample]
        edge = any(v['J'][0] == v['J'][1] and Q(v['J'][0]) in (rows[0][2][0], rows[-1][2][0]) for _, v in all_candidates if Q(v['eta'][1]) >= low)
        assert peak['at_observed_support_boundary'] == edge
    return {'rows': len(rows), 'propulsive': propulsive, 'cells': len(rows)-1, 'interior_maxima': root_count}


def verify(study, freeze, acquisition):
    record.checked(freeze); sources = record.acquisition(acquisition, freeze)
    assert study['freeze_sha256'] == freeze and study['acquisition_sha256'] == acquisition and study['version'] == record.VERSION and study['status'] == 'PASS'
    assert all(study[k] is False for k in ['physical_uncertainty_bounds', 'untouched_holdout', 'specimen_identity_authenticated', 'geometry_or_material_inferred'])
    assert study['new_measurements'] == 0 and study['operating_authority'] == 'none'
    pi = gauss_pi()
    with localcontext() as ctx:
        ctx.prec = 160; low, high = map(dec, study['pi']); assert low <= pi-D('1e-145') <= pi+D('1e-145') <= high and high-low < D('1e-100')
    specs = record.load(record.HERE/'requests.json')['curves']; assert len(study['curves']) == len(specs)
    checks = []
    for spec, src, result in zip(specs, sources['rows'], study['curves'], strict=True):
        assert all(result[k] == spec[k] for k in ['id', 'label', 'RPM_label']) and result['body_sha256'] == src['body']['sha256']
        if src['status'] != 'ACQUIRED': assert result['status'] == 'UNAVAILABLE_SOURCE' and result['reason'] == src['status']; continue
        raw = (record.HERE/src['body']['path']).read_bytes()
        try: source(raw)
        except (AssertionError, ValueError, UnicodeError): assert result['status'] == 'PARSE_REFUSAL'; continue
        assert result['status'] == 'PROCESSED'; checks.append({'id': result['id'], **verify_curve(raw, result, pi)})
    points = [p for c in study['curves'] for p in c.get('rows', [])]; cells = [p for c in study['curves'] for p in c.get('cells', [])]
    expected = {'registered_curves': len(specs), 'curve_statuses': dict(Counter(c['status'] for c in study['curves'])), 'rows': len(points),
        'regimes': dict(Counter(p['regime'] for p in points)), 'rounding_compatible': dict(Counter(str(p['rounding_compatible']) for p in points)),
        'ideal_gap_statuses': dict(Counter(p['ideal_gap_status'] for p in points)), 'cells': len(cells), 'cell_statuses': dict(Counter(c['status'] for c in cells)),
        'interior_maximum_certificates': sum(c['kind'] == 'INTERIOR_MAXIMUM' for cell in cells for c in cell['candidates']),
        'support_boundary_global_maxima': sum(c.get('interpolant_peak') is not None and c['interpolant_peak']['at_observed_support_boundary'] for c in study['curves'])}
    assert study['counts'] == expected
    return {'version': record.VERSION, 'status': 'PASS', 'study_sha256': record.sha(record.HERE/'results/study.json'), 'freeze_sha256': freeze,
        'acquisition_sha256': acquisition, 'checks': checks, 'counts': expected, 'primary_physics_or_study_imported': False,
        'arithmetic': 'Separate Decimal parsing; exact corners; Decimal110 quadratic extrema and disk power; Decimal160 Gauss-Legendre pi; 1e-90 arithmetic comparison floor only for finite Decimal references.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--acquisition-sha256', required=True); p.add_argument('--study-sha256', required=True); p.add_argument('--audit-sha256'); a = p.parse_args()
    target = record.HERE/'results/study.json'; assert record.sha(target) == a.study_sha256
    obj = verify(record.load(target), a.freeze_sha256, a.acquisition_sha256); path = record.HERE/'results/audit.json'
    if a.mode == 'capture': record.write(path, obj)
    elif record.sha(path) != a.audit_sha256 or path.read_bytes() != record.encoded(obj): raise ValueError('exact audit replay')
    print({'status': 'PASS', 'mode': a.mode, 'sha256': record.sha(path), 'counts': obj['counts']})
