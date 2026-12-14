"""Resource-limited shaft service and thermal comparison envelopes (T2 model)."""

import importlib.util
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


t = module('delivered_thermal', HERE.parent / 'continuous-coolant-v1/thermal.py')
b = t.b
D = b.D
CONDITIONS = ('source_ambient', 'hot_320K')
ENERGIES = ('requested_shaft_J', 'delivered_shaft_J', 'unmet_shaft_J',
            'carrier_withdrawn_J', 'converter_input_J', 'storage_lost_J',
            'buffer_withdrawn_J', 'heat_J', 'remaining_carrier_J', 'remaining_buffer_J')
THERMAL = ('maximum_temperature_K', 'final_temperature_K', 'coolant_input_J',
           'rejected_heat_J', 'thermal_change_J', 'thermal_ledger_residual_J', 'system_ledger_residual_J')


def exact_maps(card):
    return {k: tuple((F(x), F(y)) for x, y in card['efficiency_maps'][k]['points'])
            for k in ('transmission', 'motor', 'inverter')}


def value(points, x):
    if not 0 <= x <= 1:
        raise ValueError('drive map extrapolation')
    for (a, y), (z, w) in zip(points, points[1:]):
        if a <= x <= z:
            return y + (w - y) * (x - a) / (z - a)
    raise ValueError('drive map gap')


def monotonicity(card):
    """Exact rational sufficient proof: g - x*g' > 0 on each map span."""
    maps = exact_maps(card)
    knots = sorted({x for points in maps.values() for x, _ in points})
    proof = []
    spans = [(a + (z-a)*j/16, a + (z-a)*(j+1)/16)
             for a, z in zip(knots, knots[1:]) for j in range(16)]
    for lo, hi in spans:
        ranges, slopes = [], []
        for points in maps.values():
            y, z = value(points, lo), value(points, hi)
            if min(y, z) <= 0 or max(y, z) > 1:
                raise ValueError('drive efficiencies outside (0,1]')
            ranges.append((min(y, z), max(y, z)))
            slopes.append((z - y) / (hi - lo))
        g_low = ranges[0][0] * ranges[1][0] * ranges[2][0]
        derivative_high = F(0)
        for i, slope in enumerate(slopes):
            other = [ranges[j] for j in range(3) if j != i]
            product = (other[0][0] * other[1][0], other[0][1] * other[1][1])
            derivative_high += max(slope * product[0], slope * product[1])
        margin = g_low - max(lo * derivative_high, hi * derivative_high)
        if margin <= 0:
            raise ValueError('strict drive monotonicity not proved')
        proof.append({'load_interval': [str(lo), str(hi)], 'positive_margin': str(margin)})
    return proof


def inverter(card, peak_value):
    """48-step rational brackets; clipping is justified by delivered <= demand."""
    monotonicity(card)
    maps, peak, aux = exact_maps(card), F(peak_value), F(card['auxiliary_fraction'])

    def demand(power):
        efficiency = F(1)
        for points in maps.values():
            efficiency *= value(points, power / peak)
        return power * (1 + aux) / efficiency

    maximum = demand(peak)

    @lru_cache(maxsize=32768)
    def root(target):
        target = F(target)
        if target <= 0:
            return F(0), F(0)
        if target >= maximum:
            return peak, peak
        lo, hi = F(0), peak
        for _ in range(48):
            mid = (lo + hi) / 2
            if demand(mid) <= target:
                lo = mid
            else:
                hi = mid
        return lo, hi

    return root


def cap(a, z):
    return min(a[0], z[0]), min(a[1], z[1])


def consume(remaining, requested_rate, h, ops=b):
    """Stop at zero inventory; uncertain depletion widens instantaneous power."""
    potential = ops.mul(requested_rate, h)
    used = cap(remaining, potential)
    end = (max(D(0), ops.LOW.subtract(remaining[0], potential[1])),
           max(D(0), ops.HIGH.subtract(remaining[1], potential[0])))
    if remaining[1] == 0:
        actual, regime = ops.ZERO, 'empty'
    elif remaining[0] >= potential[1]:
        actual, regime = requested_rate, 'available'
    else:
        actual, regime = (D(0), requested_rate[1]), 'depletion_possible'
    return actual, used, end, regime


def solve(mission, card, design, factor, backend=None):
    ops, thermal = (b, t) if backend is None else backend
    if type(factor) is not int or factor not in (1, 4, 16, 64):
        raise ValueError('unregistered refinement')
    if card['chain'] != 'hydrogen_fc' or not 0 < card['buffer']['efficiency'] <= 1:
        raise ValueError('hydrogen FC and dissipative buffer required')
    if not 0 <= card['auxiliary_fraction'] or not 0 <= card['thermal']['coolant_fraction'] <= 1:
        raise ValueError('invalid auxiliary or coolant fraction')
    for name in ('converter',):
        if any(not 0 < y <= 1 for _, y in card['efficiency_maps'][name]['points']):
            raise ValueError('dissipative converter required')
    maps = ops.prepared(card)
    peak_value = max(max(s['shaft_W']) for s in mission['segments'])
    peak = ops.point(peak_value)
    inverse = inverter(card, peak_value)
    rating = ops.point(design['converter_rating_W'])
    eta, aux, loss, cf = (ops.point(v) for v in (card['buffer']['efficiency'], card['auxiliary_fraction'],
                                               card['carrier']['storage_loss_fraction'], card['thermal']['coolant_fraction']))
    ramp = ops.mul(rating, ops.point(card['buffer']['ramp_fraction_per_s']))
    capacity, conductance = (ops.point(design[k]) for k in ('capacity_J_K', 'conductance_W_K'))
    fuel, buffer, power_cap = (ops.point(design[k]) for k in ('carrier_available_J', 'buffer_available_J', 'buffer_available_W'))
    if min(fuel[0], buffer[0], power_cap[0]) < 0 or rating[0] <= 0:
        raise ValueError('invalid installed resources')
    initial_fuel, initial_buffer = fuel, buffer
    states = {name: ops.point(mission['segments'][0]['temperature_K'] if name == 'source_ambient' else 320)
              for name in CONDITIONS}
    initial = dict(states)
    maxima = dict(states)
    rejected = {name: ops.ZERO for name in states}
    totals = {key: ops.ZERO for key in ('requested_shaft_J', 'unmet_shaft_J', 'carrier_withdrawn_J', 'buffer_withdrawn_J')}
    delivered_rectangle = heat_rectangle = ops.ZERO
    lower = upper = D(0)
    cells = 0
    regimes = {kind: {k: 0 for k in ('available', 'empty', 'depletion_possible')} for kind in ('carrier', 'buffer')}
    for segment in mission['segments']:
        duration = ops.point(segment['duration_s'])
        a, z = map(ops.point, segment['shaft_W'])
        n = (F(segment['duration_s']) / 8).__ceil__() * factor
        if cells + n > 131072:
            raise ValueError('partition budget exceeded')
        h = ops.div(duration, ops.point(n))
        delta = ops.sub(z, a)
        support = min(a[0], z[0]), max(a[1], z[1])
        totals['requested_shaft_J'] = ops.add(totals['requested_shaft_J'], ops.mul(duration, ops.div(ops.add(a, z), ops.point(2))))
        w = thermal.weights(h, capacity, conductance)
        for j in range(n):
            p0, p1 = (ops.intersect(ops.add(a, ops.mul(delta, ops.div(ops.point(k), ops.point(n)))), support) for k in (j, j+1))
            p = min(p0[0], p1[0]), max(p0[1], p1[1])
            d0, d1, demand = (ops.demand(maps, v, peak, aux) for v in (p0, p1, p))
            command, end, _ = ops.advance(lower, upper, d0, d1, demand, rating, ramp, h)
            chemistry = ops.div(command, ops.map_range(maps['converter'], ops.div(command, rating)))
            withdrawal = ops.div(chemistry, ops.sub(ops.ONE, loss))
            _, fuel_use, next_fuel, fuel_regime = consume(fuel, withdrawal, h, ops)
            fc = ops.ZERO if fuel_regime == 'empty' else command if fuel_regime == 'available' else (D(0), command[1])
            chemical_power = ops.ZERO if fuel_regime == 'empty' else chemistry if fuel_regime == 'available' else (D(0), chemistry[1])
            full_request = ops.div(ops.nonnegative(ops.sub(demand, fc)), eta)
            requested_buffer = cap(full_request, power_cap)
            bp, buffer_use, next_buffer, buffer_regime = consume(buffer, requested_buffer, h, ops)
            # Sufficient exact service proof avoids subtracting dependent boxes.
            full_service = power_cap[0] >= full_request[1] and buffer[0] >= ops.mul(full_request, h)[1]
            if full_service:
                delivered, unmet = p, ops.ZERO
            else:
                dc = cap(ops.add(fc, ops.mul(eta, bp)), demand)
                lo, hi = inverse(dc[0])[0], inverse(dc[1])[1]
                delivered = (ops.rational(lo)[0], min(p[1], ops.rational(hi)[1])) if hasattr(ops, 'rational') else (
                    ops.LOW.divide(D(lo.numerator), D(lo.denominator)),
                    min(p[1], ops.HIGH.divide(D(hi.numerator), D(hi.denominator))))
                unmet = ops.nonnegative(ops.sub(p, delivered))
            delivered_rectangle = ops.add(delivered_rectangle, ops.mul(delivered, h))
            totals['unmet_shaft_J'] = ops.add(totals['unmet_shaft_J'], ops.mul(unmet, h))
            totals['carrier_withdrawn_J'] = ops.add(totals['carrier_withdrawn_J'], fuel_use)
            totals['buffer_withdrawn_J'] = ops.add(totals['buffer_withdrawn_J'], buffer_use)
            heat = ops.mul(ops.nonnegative(ops.sub(ops.add(chemical_power, bp), delivered)), cf)
            heat_rectangle = ops.add(heat_rectangle, ops.mul(heat, h))
            for name in states:
                ambient = ops.point(segment['temperature_K'] if name == 'source_ambient' else 320)
                result = thermal.step(states[name], heat, ambient, h, capacity, conductance, w)
                states[name] = result['end']
                rejected[name] = ops.add(rejected[name], result['rejected'])
                maxima[name] = max(maxima[name][0], result['peak'][0]), max(maxima[name][1], result['peak'][1])
            regimes['carrier'][fuel_regime] += 1
            regimes['buffer'][buffer_regime] += 1
            fuel, buffer = next_fuel, next_buffer
            lower, upper = end
            cells += 1
    # These are identities of trajectory functionals, not jointly attained corners.
    totals['delivered_shaft_J'] = ops.intersect(delivered_rectangle, ops.nonnegative(ops.sub(totals['requested_shaft_J'], totals['unmet_shaft_J'])))
    for key, initial_resource, remaining in (('carrier_withdrawn_J', initial_fuel, fuel), ('buffer_withdrawn_J', initial_buffer, buffer)):
        totals[key] = ops.intersect(totals[key], ops.nonnegative(ops.sub(initial_resource, remaining)))
    totals['converter_input_J'] = ops.mul(totals['carrier_withdrawn_J'], ops.sub(ops.ONE, loss))
    totals['storage_lost_J'] = ops.mul(totals['carrier_withdrawn_J'], loss)
    totals['heat_J'] = ops.nonnegative(ops.sub(ops.add(totals['converter_input_J'], totals['buffer_withdrawn_J']), totals['delivered_shaft_J']))
    totals['remaining_carrier_J'], totals['remaining_buffer_J'] = fuel, buffer
    coolant = ops.intersect(heat_rectangle, ops.mul(totals['heat_J'], cf))
    conditions = {}
    for name in states:
        stored = ops.mul(capacity, ops.sub(states[name], initial[name]))
        residual = ops.sub(ops.sub(coolant, rejected[name]), stored)
        exhaust = ops.mul(totals['heat_J'], ops.sub(ops.ONE, cf))
        system = ops.sub(ops.add(totals['carrier_withdrawn_J'], totals['buffer_withdrawn_J']),
                         ops.add(ops.add(totals['delivered_shaft_J'], totals['storage_lost_J']), ops.add(exhaust, ops.add(rejected[name], stored))))
        if not residual[0] <= 0 <= residual[1] or not system[0] <= 0 <= system[1]:
            raise ValueError('thermal/system identity excludes zero')
        conditions[name] = {'bounds': {key: [str(x) for x in box] for key, box in zip(THERMAL,
                                  (maxima[name], states[name], coolant, rejected[name], stored, residual, system))}}
    return {'factor': factor, 'cells': cells, 'regimes': regimes,
            'bounds': {key: [str(x) for x in totals[key]] for key in ENERGIES}, 'conditions': conditions}
