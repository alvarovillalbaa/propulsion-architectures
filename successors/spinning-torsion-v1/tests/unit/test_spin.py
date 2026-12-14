"""T1 exact operator/arithmetic checks and T2 authored dimensionless rod controls."""
import copy
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from intervals import I,pi_bounds,trig_point,trig_box
import spin
import reference as ref
import audit


class Arithmetic(unittest.TestCase):
    def test_rational_arithmetic(self):
        q=F(1,7)+F(2,11)*F(3,13)
        v=I(F(1,7))+I(F(2,11))*F(3,13)
        self.assertLessEqual(F(v.lo),q);self.assertGreaterEqual(F(v.hi),q)

    def test_sign_multiplication(self):
        a=I(-2,3)*I(-5,7)
        self.assertEqual(a.dump(),['-15','21'])

    def test_square_crosses_zero(self):
        self.assertEqual(I(-2,3).square().dump(),['0','9'])

    def test_sqrt_exact_predicates(self):
        v=I(2).sqrt()
        self.assertLessEqual(F(v.lo)**2,2);self.assertGreaterEqual(F(v.hi)**2,2)

    def test_zero_denominator_denied(self):
        with self.assertRaises(ValueError):I(1)/I(-1,1)

    def test_pi_machin_contains_rounded_control(self):
        pi=pi_bounds();q=F('3.14159265358979323846264338327950288419716939937510582097494')
        self.assertLess(abs(F(pi.lo)-q),F(1,10**58))

    def test_trig_exact_identities(self):
        self.assertEqual(trig_point(0).dump(),['0','0'])
        self.assertEqual(trig_point(0,True).dump(),['1','1'])
        pi=pi_bounds();s=trig_box(pi/2);c=trig_box(pi,True)
        self.assertLessEqual(s.lo,1);self.assertEqual(s.hi,1)
        self.assertEqual(c.lo,-1);self.assertGreaterEqual(c.hi,-1)

    def test_trig_domain_denied(self):
        with self.assertRaises(ValueError):trig_point(5)


class RodControls(unittest.TestCase):
    def test_dense_green_operator_constant_oracle(self):
        n=7
        for i,row in enumerate(ref.weights(n)):
            s=F(i,n);self.assertEqual(sum(row),s-s*s/2)

    def test_prefix_green_operator_linear_oracle(self):
        n=10;out=spin.kernel([j/n for j in range(n+1)])
        for i,v in enumerate(out):
            s=i/n;self.assertAlmostEqual(v,s/2-s**3/6,places=14)

    def test_zero_spin(self):
        state=spin.equilibrium(0,0.37,12)
        self.assertTrue(all(float(v)==0.37 for v in state['profile']))

    def test_contraction_outside_scope_denied(self):
        with self.assertRaises(ValueError):spin.equilibrium(2.01,0.4,16)
        with self.assertRaises(ValueError):ref.fixed_point_enclosure(I(2.01),I(.4),['.4']*17)

    def test_unordered_profile_domain_denied(self):
        with self.assertRaises(ValueError):ref.fixed_point_enclosure(I(.3),I(.4),['3']*17)

    def test_nonlinear_bvp_independent_shoot(self):
        eta=.3;beta=math.pi/6;state=spin.equilibrium(eta,beta,32)
        box=ref.fixed_point_enclosure(I('.3'),pi_bounds()/6,state['profile'])
        tip=ref.shoot_equilibrium(eta,beta,512)
        self.assertLess(abs(tip-float(state['profile'][-1])),float(box['uniform_profile_error_upper_rad']))
        self.assertLess(tip,beta)

    def test_constant_potential_spin_sign(self):
        eta=I('.3');pi=pi_bounds();base=pi.square()/4
        a=ref.spectrum(eta,I(0),'0',['0']*17,'0',32)
        b=ref.spectrum(eta,pi/2,'1/2',[str(math.pi/2)]*17,'0',32)
        self.assertGreater(F(a['lambda_interval'][0]),F(base.hi))
        self.assertLess(F(b['lambda_interval'][1]),F(base.lo))

    def test_temple_contains_numerical_sturm_shoot(self):
        eta=.3;beta=math.pi/6;state=spin.equilibrium(eta,beta,32)
        eq=ref.fixed_point_enclosure(I('.3'),pi_bounds()/6,state['profile'])
        bounds=ref.spectrum(I('.3'),pi_bounds()/6,'1/6',state['profile'],eq['uniform_profile_error_upper_rad'],128)
        lam=spin.eigenvalue(eta,beta,state['profile'],512)
        self.assertLessEqual(float(bounds['lambda_interval'][0]),lam)
        self.assertGreaterEqual(float(bounds['lambda_interval'][1]),lam)

    def test_forged_profile_residual_increases(self):
        state=spin.equilibrium(.3,.4,16);bad=copy.deepcopy(state['profile']);bad[-1]=str(float(bad[-1])+.03)
        good=ref.fixed_point_enclosure(I('.3'),I('.4'),state['profile'])
        wrong=ref.fixed_point_enclosure(I('.3'),I('.4'),bad)
        self.assertGreater(float(wrong['uniform_profile_error_upper_rad']),100*float(good['uniform_profile_error_upper_rad']))


class ReadbackControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # T2 distinct dimensional fixture,not the source blade or registered grid.
        cls.card={'geometry':{'span_m':'.7','chord_m':'.8','thickness_m':'.2'},
                  'material':{'youngs_modulus_Pa':'20','density_kg_m3':'2'}}
        cls.sec={'J_lower_exact':'.003','J_upper_exact':'.00300000001'}
        cls.p={'profile_elements':[8,16],'maximum_Picard_iterations':200,'integration_cells':64,
               'maximum_uniform_profile_error_rad':'.01','maximum_relative_frequency_enclosure_width':'.01',
               'numerical_eigenvalue_control_absolute_tolerance':'.00001','maximum_profile_refinement_gap_rad':'.01',
               'maximum_relative_frequency_refinement_gap':'.01','independent_BVP_RK4_steps':256,
               'numerical_BVP_control_absolute_tolerance_rad':'.000001','poisson_ratios':['.2'],
               'rotation_RPM':['.7'],'root_pitch_over_pi':['1/6'],'limits':['T2 fixture only']}
        par=ref.params(cls.card,cls.sec,'.2','.7','1/6')
        eta=(float(par['eta'].lo)+float(par['eta'].hi))/2;scale=(float(par['scale'].lo)+float(par['scale'].hi))/2
        row={'nu':'.2','rpm':'.7','root_pitch_over_pi':'1/6','parameters':{k:par[k].dump() for k in ['eta','beta','scale']},
             'meshes':[spin.solve(eta,math.pi/6,n,scale,128) for n in [8,16]]}
        cls.report={'version':'T2','freeze_sha256':'fixture','source_contract_sha256':'fixture','cases':[row],
                    'empirical_validation':False,'material_parameters_identified':False,'coupled_spinning_blade_model':False,
                    'control_authority':'none','proof_limits':cls.p['limits']}

    def check(self,report):return audit.check(report,self.card,self.sec,self.p)

    def test_distinct_fixture_admitted(self):
        out=self.check(self.report)
        self.assertEqual(out['status'],'PASS',out['errors'])

    def test_physical_promotion_denied(self):
        bad=copy.deepcopy(self.report);bad['empirical_validation']=True
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_erased_case_denied(self):
        bad=copy.deepcopy(self.report);bad['cases']=[]
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_forged_parameter_denied(self):
        bad=copy.deepcopy(self.report);bad['cases'][0]['parameters']['eta']=['0','0']
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_incomplete_profile_denied(self):
        bad=copy.deepcopy(self.report);bad['cases'][0]['meshes'][-1]['profile'].pop()
        self.assertEqual(self.check(bad)['status'],'FAIL')


if __name__=='__main__':unittest.main()
