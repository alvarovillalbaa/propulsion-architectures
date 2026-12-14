"""T2 analytic dispatch and map fixtures; no source mission is evaluated here."""

import importlib.util
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D
import unittest
import sys


HERE=Path(__file__).resolve().parents[2]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
primary=module('continuous_bounds',HERE/'enclosure.py')
reference=module('rational_bounds',HERE/'reference.py')
sys.path.insert(0,str(HERE))
import study


def card():
    return {'chain':'hydrogen_fc','auxiliary_fraction':0.,'efficiency_maps':{name:{'points':[[0.,1.],[1.,1.]]}
            for name in ('transmission','motor','inverter','converter')},
            'buffer':{'ramp_fraction_per_s':.2,'efficiency':1.,'energy_J_kg':100.,'usable_fraction':1.,'power_W_kg':10.},
            'carrier':{'storage_loss_fraction':0.}}


def mission(segments):
    return {'segments':[{'duration_s':h,'shaft_W':[a,b]} for h,a,b in segments]}


def inside(result,key,value):
    lo,hi=map(D,result['bounds'][key]);return lo<=D(value)<=hi


class EnclosureControls(unittest.TestCase):
    def test_native_energy_name_mapping_regression(self):
        bounds={k:['100','101'] for k in ('converter_input_J','buffer_withdrawn_J','carrier_withdrawn_J','heat_J')}
        bounds['required_buffer_mass_kg']=['1','2']
        legacy={'energy':{'carrier_input_J':90.,'buffer_withdrawn_J':100.,'carrier_withdrawn_J':100.,'heat_J':100.},
                'mass_ledger_kg':{'buffer':1.5}}
        result=study.derived(bounds,legacy)
        self.assertEqual(result['legacy_energy_relations']['converter_input_J'],'below_interval')
        self.assertEqual(result['legacy_buffer_resource_assessment'],'indeterminate')

    def test_directed_fraction_arithmetic(self):
        x=primary.div(primary.point(1),primary.point(3));q=F(1,3)
        self.assertLessEqual(F(x[0]),q);self.assertGreaterEqual(F(x[1]),q)
        self.assertLessEqual(primary.mul((-D(2),D(3)),(-D(4),D(5)))[0],-12)
        self.assertGreaterEqual(primary.mul((-D(2),D(3)),(-D(4),D(5)))[1],15)

    def test_constant_ramp_integrals(self):
        c=card();m=mission([(10,100,100)]);r=primary.solve(m,c,50.,16)
        self.assertTrue(inside(r,'fc_output_J',375))
        self.assertTrue(inside(r,'buffer_withdrawn_J',625))
        self.assertTrue(inside(r,'shaft_J',1000))
        self.assertTrue(inside(r,'peak_buffer_stored_W',100))
        self.assertTrue(inside(r,'required_buffer_mass_kg',10))

    def test_converter_efficiency_and_storage_loss(self):
        c=card();c['efficiency_maps']['converter']['points']=[[0.,.5],[1.,.5]];c['carrier']['storage_loss_fraction']=.2
        r=primary.solve(mission([(10,100,100)]),c,50.,16)
        self.assertTrue(inside(r,'converter_input_J',750))
        self.assertTrue(inside(r,'heat_J',375))
        self.assertTrue(inside(r,'carrier_withdrawn_J',937.5))

    def test_downward_curtailment_and_state_carry(self):
        c=card();r=primary.solve(mission([(5,100,100),(5,10,10),(5,100,100)]),c,50.,32)
        self.assertTrue(inside(r,'fc_output_J',345))
        self.assertTrue(inside(r,'buffer_withdrawn_J',705))
        self.assertTrue(inside(r,'final_fc_output_W',50))

    def test_falling_affine_exact_case(self):
        c=card();c['buffer']['ramp_fraction_per_s']=.1
        r=primary.solve(mission([(30,120,60)]),c,100.,32)
        self.assertTrue(inside(r,'fc_output_J',2100))
        self.assertTrue(inside(r,'buffer_withdrawn_J',600))
        self.assertTrue(inside(r,'peak_buffer_stored_W',120))

    def test_refinement_tightens_authored_energy(self):
        c=card();m=mission([(10,100,100)])
        rows=[primary.solve(m,c,50.,n) for n in (1,4,16)]
        widths=[D(r['bounds']['buffer_withdrawn_J'][1])-D(r['bounds']['buffer_withdrawn_J'][0]) for r in rows]
        self.assertGreater(widths[0],widths[1]);self.assertGreater(widths[1],widths[2])

    def test_nonmonotone_map_extrema_include_interior_knot(self):
        points=[(D(0),D('.9')),(D('.5'),D('.4')),(D(1),D('.95'))]
        lo,hi=primary.map_range(points,(D('.2'),D('.8')))
        self.assertLessEqual(lo,D('.4'));self.assertGreaterEqual(hi,D('.7'))
        exact=reference.extrema([(F(x),F(y)) for x,y in points],F(1,5),F(4,5))
        self.assertLessEqual(F(lo),exact[0]);self.assertGreaterEqual(F(hi),exact[1])

    def test_nonmonotone_demand_encloses_independent_points(self):
        c=card();c['efficiency_maps']['motor']['points']=[[0.,.9],[.5,.4],[1.,.95]]
        maps=primary.prepared(c);box=primary.demand(maps,(D(10),D(100)),primary.point(100),primary.ZERO)
        for k in range(10,101):
            eff=reference.value([(F(x),F(y)) for x,y in c['efficiency_maps']['motor']['points']],F(k,100))
            actual=F(k)/eff
            self.assertLessEqual(F(box[0]),actual);self.assertGreaterEqual(F(box[1]),actual)

    def test_independent_local_rational_enclosures_fit_primary(self):
        c=card();m=mission([(7,80,120),(6,120,20),(4,70,70)])
        a=primary.solve(m,c,50.,4);b=reference.solve(m,c,50.,4)
        self.assertEqual(a['cells'],b['cells'])
        for key,value in b['bounds'].items():
            self.assertLessEqual(D(a['bounds'][key][0]),D(value[0]),key)
            self.assertGreaterEqual(D(a['bounds'][key][1]),D(value[1]),key)

    def test_invalid_denominator_intersection_and_resources_refused(self):
        with self.assertRaises(ValueError):primary.div(primary.ONE,primary.ZERO)
        with self.assertRaises(ValueError):primary.intersect((D(0),D(1)),(D(2),D(3)))
        with self.assertRaises(ValueError):primary.solve(mission([(1e8,100,100)]),card(),50.,64)
        with self.assertRaises(ValueError):primary.solve(mission([(1,100,100)]),card(),0.,1)

    def test_rational_point_and_map_checks(self):
        self.assertEqual(reference.value([(F(0),F(1,2)),(F(1),F(1))],F(1,2)),F(3,4))
        with self.assertRaises(ValueError):reference.value([(F(0),F(1)),(F(1),F(1))],F(2))

    def test_interval_boundary_ledger_contains_zero(self):
        c=card();m=mission([(7,80,120)]);r=primary.solve(m,c,50.,4)
        self.assertLessEqual(D(r['ledger_residual_J'][0]),0)
        self.assertGreaterEqual(D(r['ledger_residual_J'][1]),0)


if __name__=='__main__':unittest.main()
