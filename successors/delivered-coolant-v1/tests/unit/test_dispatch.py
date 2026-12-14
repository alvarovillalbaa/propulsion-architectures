"""T2 authored resource, service and heat controls; no source outcomes."""

import copy
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import dispatch as m
import checker

DATA_TIER = 'T2'


def fixture():
    card = {'chain': 'hydrogen_fc', 'auxiliary_fraction': 0,
            'buffer': {'efficiency': 1, 'ramp_fraction_per_s': 1},
            'carrier': {'storage_loss_fraction': 0},
            'thermal': {'coolant_fraction': 1},
            'efficiency_maps': {k: {'points': [[0, 1], [1, 1]]} for k in ('converter', 'inverter', 'motor', 'transmission')}}
    mission = {'segments': [{'duration_s': 8, 'shaft_W': [10, 10], 'temperature_K': 300}]}
    design = {'converter_rating_W': 10, 'capacity_J_K': 4, 'conductance_W_K': 2,
              'carrier_available_J': 1000, 'buffer_available_J': 1000, 'buffer_available_W': 20}
    return mission, card, design


class T2DispatchControls(unittest.TestCase):
    def contains(self, box, value):
        lo, hi = map(m.D, box)
        self.assertLessEqual(lo, m.D(str(value)))
        self.assertGreaterEqual(hi, m.D(str(value)))

    def test_tier(self):
        self.assertEqual(DATA_TIER, 'T2')

    def test_inventory_exact_depletion(self):
        power, used, end, regime = m.consume(*map(m.b.point, (3, 2, 2)))
        self.assertEqual(used, m.b.point(3)); self.assertEqual(end, m.b.ZERO)
        self.assertEqual(power, (m.D(0), m.D(2))); self.assertEqual(regime, 'depletion_possible')

    def test_empty_inventory_cannot_deliver(self):
        self.assertEqual(m.consume(*map(m.b.point, (0, 8, 2)))[:3], (m.b.ZERO, m.b.ZERO, m.b.ZERO))

    def test_inventory_boundary(self):
        self.assertEqual(m.consume(*map(m.b.point, (4, 2, 2)))[3], 'available')

    def test_inventory_uncertainty(self):
        _, used, end, _ = m.consume((m.D(1), m.D(3)), (m.D(2), m.D(4)), m.b.ONE)
        self.assertEqual(used, (m.D(1), m.D(3))); self.assertEqual(end, (m.D(0), m.D(1)))

    def test_constant_map_inverse(self):
        _, c, _ = fixture(); inverse = m.inverter(c, 10)
        for p in (0, 1, 5, 10):
            lo, hi = inverse(m.D(p)); self.assertLessEqual(lo, p); self.assertGreaterEqual(hi, p)
            self.assertLessEqual(hi-lo, F(10, 2**48))

    def test_inverse_accounts_for_actual_load_efficiency(self):
        _, c, _ = fixture(); c['efficiency_maps']['motor']['points'] = [[0, .5], [1, 1]]
        lo, hi = m.inverter(c, 10)(m.D(8))
        self.assertLessEqual(lo, F(20, 3)); self.assertGreaterEqual(hi, F(20, 3))

    def test_unproved_monotonicity_refused(self):
        _, c, _ = fixture()
        for k in ('motor', 'inverter', 'transmission'): c['efficiency_maps'][k]['points'] = [[0, .01], [1, 1]]
        with self.assertRaises(ValueError): m.monotonicity(c)

    def test_full_service_energy_identity(self):
        mission, card, design = fixture(); out = m.solve(mission, card, design, 64)
        self.assertEqual(list(map(m.D, out['bounds']['unmet_shaft_J'])), [0, 0])
        self.contains(out['bounds']['delivered_shaft_J'], 80)
        self.contains(out['bounds']['heat_J'], 0)

    def test_no_resources_no_shaft(self):
        mission, card, design = fixture(); design.update(carrier_available_J=0, buffer_available_J=0)
        out = m.solve(mission, card, design, 4)
        self.assertEqual(list(map(m.D, out['bounds']['delivered_shaft_J'])), [0, 0])
        self.contains(out['bounds']['unmet_shaft_J'], 80)

    def test_buffer_power_cap_reports_unmet(self):
        mission, card, design = fixture(); design.update(carrier_available_J=0, buffer_available_W=2)
        out = m.solve(mission, card, design, 16)
        self.contains(out['bounds']['delivered_shaft_J'], 16)
        self.contains(out['bounds']['unmet_shaft_J'], 64)

    def test_buffer_energy_depletion(self):
        mission, card, design = fixture(); design.update(carrier_available_J=0, buffer_available_J=20)
        out = m.solve(mission, card, design, 64)
        self.contains(out['bounds']['buffer_withdrawn_J'], 20)
        self.contains(out['bounds']['delivered_shaft_J'], 20)
        self.assertEqual(out['bounds']['remaining_buffer_J'], ['0', '0'])

    def test_carrier_and_buffer_latch_empty(self):
        mission, card, design = fixture(); design.update(carrier_available_J=10, buffer_available_J=10)
        out = m.solve(mission, card, design, 64)
        self.contains(out['bounds']['delivered_shaft_J'], 20)
        self.assertGreater(out['regimes']['carrier']['empty'], 0)
        self.assertGreater(out['regimes']['buffer']['empty'], 0)

    def test_storage_loss_and_conversion_heat(self):
        mission, card, design = fixture(); card['carrier']['storage_loss_fraction'] = .5
        card['efficiency_maps']['converter']['points'] = [[0, .5], [1, .5]]
        out = m.solve(mission, card, design, 64)
        self.assertGreater(m.D(out['bounds']['heat_J'][0]), 60)
        for condition in out['conditions'].values(): self.contains(condition['bounds']['system_ledger_residual_J'], 0)

    def test_ambient_heating_is_signed(self):
        out = m.t.step(*map(m.b.point, (290, 0, 310, 1, 4, 2)))
        self.assertLess(out['rejected'][1], 0)

    def test_refinement_domain(self):
        with self.assertRaises(ValueError): m.solve(*fixture(), 2)

    def test_negative_resources_refused(self):
        mission, card, design = fixture(); design['buffer_available_J'] = -1
        with self.assertRaises(ValueError): m.solve(mission, card, design, 1)

    def test_non_dissipative_converter_refused(self):
        mission, card, design = fixture(); card['efficiency_maps']['converter']['points'][0][1] = 2
        with self.assertRaises(ValueError): m.solve(mission, card, design, 1)

    def test_constant_buffer_heat_closed_form(self):
        from decimal import Context
        mission, card, design = fixture(); design['carrier_available_J'] = 0
        card['buffer']['efficiency'] = .5; design['buffer_available_W'] = 40
        out = m.solve(mission, card, design, 16)
        ctx = Context(prec=80)
        expected = ctx.subtract(m.D(305), ctx.multiply(m.D(5), ctx.exp(m.D(-4))))
        self.contains(out['conditions']['source_ambient']['bounds']['final_temperature_K'], expected)
        self.contains(out['bounds']['heat_J'], 80)

    def test_separate_arithmetic_contains_authored_case(self):
        mission, card, design = fixture(); design.update(carrier_available_J=12, buffer_available_J=9)
        primary = m.solve(mission, card, design, 16)
        other = checker.solve(mission, card, design, 16)
        for section in ('bounds',):
            for key, (lo, hi) in other[section].items():
                a, z = map(m.D, primary[section][key])
                self.assertLessEqual(a, m.D(lo)); self.assertGreaterEqual(z, m.D(hi))
        for name in m.CONDITIONS:
            for key, (lo, hi) in other['conditions'][name]['bounds'].items():
                a, z = map(m.D, primary['conditions'][name]['bounds'][key])
                self.assertLessEqual(a, m.D(lo)); self.assertGreaterEqual(z, m.D(hi))


if __name__ == '__main__': unittest.main()
