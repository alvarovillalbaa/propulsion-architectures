"""T2 synthetic accounting checks; no physical-validation claim."""
from copy import deepcopy
from decimal import Decimal, localcontext
import json
from pathlib import Path
import unittest

from propulsion_architectures import evaluate, optimize_buffer, pareto, validate_card, validate_mission
from propulsion_architectures.model import efficiency

ROOT = Path(__file__).resolve().parents[2]


def load(path): return json.loads((ROOT / path).read_text())


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.m = load('reference_missions/light.json')
        self.c = load('component_cards/battery.json')

    def constant(self):
        self.m['segments'] = [dict(self.m['segments'][0], duration_s=1800, shaft_W=[10000,10000], reserve=True)]
        self.c['auxiliary_fraction'] = 0
        self.c['carrier']['storage_loss_fraction'] = 0
        self.c['ratings']['continuous_fraction'] = 1
        for name, curve in self.c['efficiency_maps'].items():
            e = .8 if name == 'discharge' else 1
            curve['points'] = [[0,e],[1,e]]
        return evaluate(self.m,self.c,trace=True)

    def test_constant_analytic_energy(self):
        r = self.constant()
        self.assertAlmostEqual(r['gross_source_J'], 10000*1800/.8, places=6)
        self.assertAlmostEqual(r['energy']['shaft_J'], 10000*1800, places=6)

    def test_constant_mass_independent_decimal(self):
        r = self.constant()
        with localcontext() as ctx:
            ctx.prec = 40
            d = Decimal
            fuel = d(22500000)/(d(900000)*d('.8')*d('.92'))
            mass = fuel*d('1.12') + d(2500)/d(2500)
            for name, comp in self.c['components'].items():
                basis = d(10000) if comp['rating_basis'] == 'shaft_peak' else d(10000)
                mass += basis/d(str(comp['W_kg']))
            self.assertLess(abs(r['installed_mass_kg']-float(mass))/float(mass),1e-12)

    def test_transient_decimal_conservation(self):
        for chain in ('battery','conventional','saf','hydrogen_fc','hydrogen_combustion'):
            r = evaluate(self.m,load('component_cards/'+chain+'.json'),trace=True)
            for row in r['trajectory']:
                D = lambda k: Decimal(str(row[k]))
                residual = D('source_J') - (D('shaft_W')*D('dt_s')+D('storage_lost_J')+D('exhaust_J')+D('rejected_J')+D('thermal_change_J'))
                self.assertLess(abs(residual)/max(Decimal(1),D('source_J')),Decimal('1e-12'))

    def test_reserve_is_included(self):
        r = evaluate(self.m,self.c)
        self.assertGreater(r['energy']['reserve_source_J'], r['energy']['reserve_shaft_J'])
        self.assertLess(r['energy']['reserve_shaft_J'],r['energy']['shaft_J'])

    def test_usable_vs_gross(self):
        a=evaluate(self.m,self.c)
        self.c['carrier']['usable_fraction'] *= .5
        b=evaluate(self.m,self.c)
        self.assertAlmostEqual(b['mass_ledger_kg']['energy_carrier'],2*a['mass_ledger_kg']['energy_carrier'])
        self.assertEqual(a['gross_source_J'],b['gross_source_J'])

    def test_storage_loss_is_separate(self):
        r=evaluate(self.m,self.c)
        self.assertGreater(r['energy']['storage_lost_J'],0)
        self.assertLess(abs(r['energy']['carrier_input_J']+r['energy']['storage_lost_J']-r['energy']['carrier_withdrawn_J'])/r['energy']['carrier_withdrawn_J'],1e-12)

    def test_buffer_energy_is_not_free(self):
        r=evaluate(self.m,load('component_cards/hydrogen_fc.json'))
        self.assertGreater(r['energy']['buffer_withdrawn_J'],0)
        self.assertAlmostEqual(r['gross_source_J'],r['energy']['carrier_withdrawn_J']+r['energy']['buffer_withdrawn_J'])
        self.assertGreaterEqual(r['buffer_available_J']+1e-6,r['buffer_required_stored_J'])

    def test_buffer_rating_covers_instantaneous_start_peak(self):
        c=load('component_cards/hydrogen_fc.json')
        r=evaluate(self.m,c,trace=True)
        peak=self.m['segments'][0]['shaft_W'][0]
        # At t=0 the fuel cell is stopped. All DC demand comes from the buffer.
        expected=peak/(.98*.94*.96)*(1+c['auxiliary_fraction'])/c['buffer']['efficiency']
        self.assertAlmostEqual(r['buffer_peak_W'],expected)
        self.assertGreater(r['buffer_peak_W'],r['trajectory'][0]['buffer_withdrawn_W'])
        self.assertGreaterEqual(r['buffer_available_W']+1e-6,expected)
        refined=evaluate(self.m,c,step_s=7.5)
        self.assertEqual(r['buffer_peak_W'],refined['buffer_peak_W'])

    def test_missing_buffer_is_not_implicitly_supplied(self):
        c=load('component_cards/hydrogen_fc.json');c['buffer']['capacity_fraction']=.5
        r=evaluate(self.m,c)
        self.assertIn('buffer_capacity',r['constraints'])
        self.assertIsNone(r['unmet_shaft_J'])
        self.assertGreater(r['unmet_buffer_stored_J']+r['unmet_buffer_peak_W'],0)

    def test_optimized_buffer_is_grid_optimum(self):
        r=optimize_buffer(self.m,load('component_cards/hydrogen_fc.json'))
        candidates=[x for x in r['candidates'] if x['status']=='conditional']
        if candidates:self.assertEqual(r['selected']['installed_mass_kg'],min(x['installed_mass_kg'] for x in candidates))
        else:self.assertIsNone(r['selected'])

    def test_thermal_constraint(self):
        self.c['thermal']['sizing_fraction']=.1
        self.assertIn('coolant_temperature',evaluate(self.m,self.c)['constraints'])

    def test_continuous_rating(self):
        self.m['segments'][0]['duration_s']=400
        self.assertIn('continuous_rating_duration',evaluate(self.m,self.c)['constraints'])

    def test_domain_rejected_without_extrapolation(self):
        self.m['segments'][0]['temperature_K']=330
        r=evaluate(self.m,self.c)
        self.assertEqual(r['status'],'unsupported');self.assertIsNone(r['unmet_shaft_J'])

    def test_missing_component_rejected(self):
        del self.c['components']['pumps_compressors']
        with self.assertRaises(ValueError):validate_card(self.c)

    def test_lhv_basis_required(self):
        c=load('component_cards/conventional.json');c['carrier']['basis']='HHV'
        with self.assertRaises(ValueError):validate_card(c)

    def test_units_rejected(self):
        self.m['units']['energy']='Wh'
        with self.assertRaises(ValueError):validate_mission(self.m)

    def test_nans_bools_negative_rejected(self):
        for value in (float('nan'),float('inf'),True,-1,0):
            c=deepcopy(self.c);c['carrier']['energy_J_kg']=value
            with self.assertRaises(ValueError):validate_card(c)

    def test_map_order_and_efficiency(self):
        for points in ([[0,.9],[0,.9],[1,.9]],[[0,.9],[1,1.01]]):
            self.c['efficiency_maps']['motor']['points']=points
            with self.assertRaises(ValueError):validate_card(self.c)

    def test_no_reserved_segment_rejected(self):
        for s in self.m['segments']:s['reserve']=False
        with self.assertRaises(ValueError):validate_mission(self.m)

    def test_unknown_ablation(self):
        with self.assertRaises(ValueError):evaluate(self.m,self.c,ablation='all')

    def test_grid_budget(self):
        with self.assertRaises(ValueError):evaluate(self.m,self.c,step_s=.001)

    def test_propulsive_boundary_separate(self):
        a=evaluate(self.m,self.c)
        self.c['efficiency_maps']['propulsive']['points']=[[0,.5],[1,.5]]
        b=evaluate(self.m,self.c)
        self.assertEqual(a['gross_source_J'],b['gross_source_J'])
        self.assertNotEqual(a['propulsive_efficiency'],b['propulsive_efficiency'])

    def test_containment_omission_does_not_gain_energy(self):
        a=evaluate(self.m,self.c);b=evaluate(self.m,self.c,ablation='containment')
        self.assertLess(b['installed_mass_kg'],a['installed_mass_kg'])
        self.assertEqual(a['gross_source_J'],b['gross_source_J'])

    def test_saf_changes_carrier_not_engine(self):
        a=load('component_cards/conventional.json');b=load('component_cards/saf.json')
        self.assertEqual(a['components'],b['components']);self.assertEqual(a['efficiency_maps'],b['efficiency_maps'])

    def test_heldout_interpolation(self):
        for path in (ROOT/'component_cards').glob('*.json'):
            c=json.loads(path.read_text())
            for key, curve in c['efficiency_maps'].items():
                for load, value in curve['heldout']:self.assertAlmostEqual(efficiency(c,key,load),value)

    def test_step_refinement(self):
        c=load('component_cards/hydrogen_fc.json')
        r=[evaluate(self.m,c,step_s=s) for s in (30,15,7.5)]
        self.assertLess(abs(r[1]['gross_source_J']-r[2]['gross_source_J'])/r[2]['gross_source_J'],.01)

    def test_pareto_excludes_infeasible(self):
        rows=[{'status':'conditional','installed_mass_kg':1,'gross_source_J':2},
              {'status':'conditional','installed_mass_kg':2,'gross_source_J':3},
              {'status':'infeasible','installed_mass_kg':0,'gross_source_J':0}]
        self.assertEqual(pareto(rows),rows[:1])

    def test_ideal_lossless_chain(self):
        self.constant()
        self.c['efficiency_maps']['discharge']['points']=[[0,1],[1,1]]
        r=evaluate(self.m,self.c)
        self.assertEqual(r['energy']['heat_J'],0)
        self.assertEqual(r['mass_ledger_kg']['cooling'],0)
        self.assertEqual(r['maximum_normalized_residual'],0)


if __name__=='__main__':unittest.main()
