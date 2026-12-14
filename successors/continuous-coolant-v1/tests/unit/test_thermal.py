"""T2 analytic controls; no source mission temperature outcomes examined."""

import sys
import unittest
from pathlib import Path
from decimal import Context, Decimal as D

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import thermal as t
import reference as r


class ThermalControls(unittest.TestCase):
    def contains(self,box,value):self.assertLessEqual(box[0],value);self.assertGreaterEqual(box[1],value)

    def test_exponential_independent_values(self):
        ctx=Context(prec=80)
        for x in ('0','.001','.25','1','10','100'):
            self.contains(t.exponential_negative(t.b.point(x)),ctx.exp(D(x).copy_negate()))
        self.assertEqual(t.exponential_negative(t.b.ZERO),t.b.ONE)

    def test_exponential_domain(self):
        for arg in ((D(-1),D(0)),(D(2),D(1)),(D('1e20'),D('1e20'))):
            with self.assertRaises(ValueError):t.exponential_negative(arg)

    def test_constant_forcing_closed_form(self):
        ctx=Context(prec=80);e=ctx.exp(D('-0.5'))
        expected=ctx.add(ctx.multiply(e,D(300)),ctx.multiply(ctx.subtract(D(1),e),D(340)))
        self.contains(t.step(*map(t.b.point,(300,80,300,1,4,2)))['end'],expected)

    def test_stationary_equilibrium(self):
        value=t.step(*map(t.b.point,(340,80,300,1,4,2)))
        self.contains(value['end'],D(340));self.contains(value['rejected'],D(80))

    def test_zero_input_cooling(self):
        v=t.step(*map(t.b.point,(350,0,300,1,4,2)))
        self.assertGreater(v['rejected'][0],0);self.assertLess(v['stored'][1],0)
        self.contains(v['peak'],D(350))

    def test_signed_environmental_heating(self):
        v=t.step(*map(t.b.point,(290,0,310,1,4,2)))
        self.assertLess(v['rejected'][1],0);self.assertGreater(v['stored'][0],0)
        self.contains(t.b.add(v['rejected'],v['stored']),D(0))

    def test_interior_pulse_exceeds_endpoint_screen(self):
        coarse=t.step(t.b.point(300),(D(0),D(100)),*map(t.b.point,(300,1,1,1)))
        first=t.step(*map(t.b.point,(300,100,300,'.4',1,1)))
        last=t.step(first['end'],t.b.ZERO,*map(t.b.point,(300,'.6',1,1)))
        self.assertLess(last['end'][1],325);self.assertGreater(first['peak'][0],325)
        self.assertLess(coarse['peak'][0],325);self.assertGreater(coarse['peak'][1],325)

    def test_state_carries_across_ambient_jump(self):
        first=t.step(*map(t.b.point,(350,0,300,1,4,2)))
        last=t.step(first['end'],t.b.ZERO,*map(t.b.point,(320,1,4,2)))
        reset=t.step(*map(t.b.point,(320,0,320,1,4,2)))
        self.assertGreater(last['end'][0],reset['end'][1])

    def test_positive_integration_weights(self):
        e,c,k,hk=t.weights(*map(t.b.point,(1,4,2)))
        for box in (e,c,k,hk):self.assertGreaterEqual(box[0],0);self.assertLessEqual(box[1],1)
        self.contains(t.b.add(e,c),D(1));self.contains(t.b.add(k,hk),D(1))

    def test_heat_ledger(self):
        v=t.step(*map(t.b.point,(340,80,300,1,4,2)))
        self.contains(t.b.sub(t.b.sub(t.b.point(80),v['rejected']),v['stored']),D(0))

    def test_invalid_coefficients_and_kelvin(self):
        for values in ((300,0,300,0,4,2),(300,0,300,1,0,2),(300,0,300,1,4,0),(0,0,300,1,4,2),(300,-1,300,1,4,2)):
            with self.assertRaises(ValueError):t.step(*map(t.b.point,values))

    def test_reference_step_contained(self):
        v=t.step(*map(t.b.point,(340,80,300,1,4,2)))
        end,rejected,peak=r.step(r.q(340),r.q(80),300,1,4,2)
        for primary,other in ((v['end'],end),(v['rejected'],rejected),(v['peak'],peak)):
            self.assertLessEqual(primary[0],other[0]);self.assertGreaterEqual(primary[1],other[1])


if __name__=='__main__':unittest.main()
