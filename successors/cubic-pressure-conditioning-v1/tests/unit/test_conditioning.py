"""T2 authored analytic states and pseudo-fluid; no registered PR cases."""
from copy import deepcopy
from decimal import Decimal as D,localcontext,getcontext,setcontext,Context,ROUND_UP,Inexact
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import conditioning as c
import independent as audit
import study


def fixture(pressures):
    with localcontext(c.context()):
        T=D(640);R=D('8.31446261815324');items=[]
        for i,(name,p,h0,s0,nu) in enumerate(zip(c.SPECIES,pressures,('0','0','-240000'),('100','150','200'),('-1','-0.5','1'))):
            p=D(p);k=D('.00001')*(i+1);kt=D('.00000002')*(i+1)
            mu=D(h0)-T*D(s0)+R*T*(p/100000).ln()+k*(p-100000)
            s=D(s0)-R*(p/100000).ln()-kt*(p-100000)
            h=mu+T*s
            items.append({'species':name,'stoichiometry':nu,'pressure_Pa':str(p),'h_J_mol':c.text(h),'s_J_mol_K':c.text(s),'mu_J_mol':c.text(mu)})
        dh=sum(D(x['stoichiometry'])*D(x['h_J_mol']) for x in items)
        ds=sum(D(x['stoichiometry'])*D(x['s_J_mol_K']) for x in items)
        return {'case_id':'authored640','temperature_K':'640','species':items,'empirical_validation':False,'control_authority':'none',
                'reaction':{'delta_h_J':c.text(dh),'delta_s_J_K':c.text(ds),'reversible_work_J':c.text(-dh+T*ds),'heat_rejected_J':c.text(-T*ds)}}


class ConditioningTests(unittest.TestCase):
    def setUp(self):
        self.ref=fixture(('100000','100000','100000'))
        self.source=fixture(('240000','85000','340000'))

    def test_compression_analytic_work_and_real_enthalpy(self):
        x=c.leg('640',self.ref['species'][0],self.source['species'][0],'1','1','1')
        with localcontext(c.context()):
            expected=D('8.31446261815324')*640*(D('2.4')).ln()+D('.00001')*140000
            self.assertLess(abs(D(x['reversible_work_on_J'])-expected),D('1e-50'))
            self.assertNotEqual(D(x['delta_h_J']),0)
            self.assertLess(abs(D(x['heat_into_stream_J'])-640*D(x['delta_s_J_K'])),D('1e-50'))

    def test_signed_expansion_and_directional_loss(self):
        x=c.leg('640',self.source['species'][2],self.ref['species'][2],'1','0.8','0.8')
        with localcontext(c.context()):
            self.assertEqual(x['direction'],'expansion')
            self.assertLess(D(x['actual_work_on_J']),0)
            self.assertGreater(D(x['lost_work_J']),0)
            self.assertLess(abs(D(x['actual_work_on_J'])-D('.8')*D(x['reversible_work_on_J'])),D('1e-50'))

    def test_full_cycle_first_second_laws(self):
        for profile in c.PROFILES:
            r=c.evaluate(self.source,self.ref,profile)['ledger']
            for field in ('first_law_residual_J','second_law_residual_J_K','pressure_work_identity_residual_J','net_loss_identity_residual_J'):
                self.assertLess(abs(D(r[field])),D('1e-45'),field)
            with localcontext(c.context()):
                self.assertLess(abs(D(r['conditioning_lost_work_J'])-640*D(r['entropy_generated_J_K'])),D('1e-45'))
        self.assertLess(D(c.evaluate(self.ref,self.ref,'reversible')['ledger']['total_heat_rejected_J']),0)

    def test_unchanged_endpoints_have_zero_loss(self):
        r=c.evaluate(self.ref,self.ref,'lossy')
        self.assertEqual(D(r['ledger']['conditioning_lost_work_J']),0)
        self.assertTrue(all(x['direction']=='unchanged' for x in r['legs']))

    def test_invalid_efficiency_and_stream(self):
        for eta in ('0','1.01','NaN',True):
            with self.assertRaises(ValueError):c.leg('640',self.ref['species'][0],self.source['species'][0],'1',eta,'1')
        wrong=deepcopy(self.source['species'][0]);wrong['species']='H2O_g'
        with self.assertRaises(ValueError):c.leg('640',self.ref['species'][0],wrong,'1','1','1')

    def test_wrong_reference_scope_and_profile(self):
        with self.assertRaises(ValueError):c.evaluate(self.source,self.ref,'measured')
        wrong=deepcopy(self.ref);wrong['empirical_validation']=True
        with self.assertRaises(ValueError):c.evaluate(self.source,wrong,'reversible')
        wrong=deepcopy(self.ref);wrong['species'][0]['pressure_Pa']='120000'
        with self.assertRaises(ValueError):c.evaluate(self.source,wrong,'reversible')
        wrong=deepcopy(self.source);wrong['species'][0]['mu_J_mol']='0'
        with self.assertRaises(ValueError):c.evaluate(wrong,self.ref,'reversible')

    def test_private_decimal_context(self):
        expected=c.evaluate(self.source,self.ref,'lossy');previous=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().rounding=ROUND_UP;getcontext().traps[Inexact]=True
            self.assertEqual(c.evaluate(self.source,self.ref,'lossy'),expected)
            self.assertEqual(getcontext().prec,8)
        finally:setcontext(previous)

    def test_gaussian_moments(self):
        with localcontext(audit.context()):
            for n in (32,64):
                for power in (0,1,7,2*n-1):
                    actual=sum(w*x**power for x,w in audit.gaussian(n))
                    self.assertLess(abs(actual-D(1)/(power+1)),D('1e-85'))

    def test_pseudo_fluid_pressure_path_vs_endpoint_residuals(self):
        card={'Tc_K':'100','pc_Pa':'5000000','acentric':'0.12'}
        x=audit.path('640','85000','240000',card)
        a,b=(audit.departures('640',p,card) for p in ('85000','240000'))
        with localcontext(audit.context()):
            ideal=D('8.31446261815324')*(D(240000)/85000).ln()
            for field,expected in [('w',640*ideal+b['g']-a['g']),('s',-ideal+b['s']-a['s']),('h',b['h']-a['h'])]:
                self.assertLess(abs(x[field]-expected),D('1e-24'),field)

    def test_strict_json(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)

    def test_registered_source_admission_is_read_only(self):
        contract,producer,_,_,old=study.sources()
        self.assertEqual(len(contract['case_order']),18)
        self.assertEqual(len(producer['cases']),18)
        self.assertEqual(len(old['rows']),36)


if __name__=='__main__':unittest.main()
