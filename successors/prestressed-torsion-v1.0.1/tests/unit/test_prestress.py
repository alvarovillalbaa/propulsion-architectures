"""T1 constitutive/section identities and T2 distinct dimensionless rod controls."""
from fractions import Fraction as F
from copy import deepcopy
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arithmetic import I
import reference as r
import solver as s
import audit


def fixture(eta='.2',pitch='1/6',cubic='.03'):
    return {'eta':I(eta),'cubic':I(cubic),'beta':r.PI*F(pitch),'ratio':F('1.1'),'root':F('.2'),
            'scale':I(1),'L':F(1),'Ip_over_A':F('.01'),'corner_r2':F('.03'),'prestrain_factor':I('.0001')}


class Constitutive(unittest.TestCase):
    def test_cubic_inverse_exact_root(self):
        root=F(2,7);a=F(5,4);b=F(1,9);q=a*root+b*root**3
        box=r.constitutive_inverse(I(a),I(b),I(q))
        self.assertLessEqual(F(box.lo),root);self.assertGreaterEqual(F(box.hi),root)

    def test_cubic_inverse_interval_family(self):
        box=r.constitutive_inverse(I(1,2),I('.02','.03'),I('-.2','-.1'))
        for a,b,q in [(1,.02,-.2),(2,.03,-.1),(1.3,.025,-.15)]:
            z=s.inverse(a,b,q);self.assertLessEqual(float(box.lo),z);self.assertGreaterEqual(float(box.hi),z)

    def test_inverse_proof_does_not_assume_guess_is_root(self):
        original=s.inverse
        try:
            s.inverse=lambda *args:10.0
            box=r.constitutive_inverse(I(1),I(1),I(2))
            self.assertLessEqual(F(box.lo),1);self.assertGreaterEqual(F(box.hi),1)
        finally:s.inverse=original

    def test_negative_stiffness_denied(self):
        with self.assertRaises(ValueError):r.constitutive_inverse(I(-1),I(1),I(1))
        with self.assertRaises(ValueError):s.inverse(1,-1,1)

    def test_section_variance_identity(self):
        c,t=F(4,5),F(1,7);A=c*t;Ip=A*(c*c+t*t)/12
        F4=A*((c**4+t**4)/80+c*c*t*t/72)
        self.assertEqual(F4-Ip*Ip/A,A*(c**4+t**4)/180)

    def test_reduced_energy_derivative(self):
        # Exact coefficient matching after eliminating axial strain.
        A,Ip,F4,E,GJ,N,z=map(F,['2','.3','.2','7','3','5','.1'])
        e=N/(E*A)-Ip*z*z/(2*A)
        moment=GJ*z+E*Ip*e*z+E*F4*z**3/2
        self.assertEqual(moment,(GJ+N*Ip/A)*z+E*(F4-Ip*Ip/A)*z**3/2)

    def test_preload_profile_endpoints(self):
        self.assertEqual(s.rigidity(1,.2,1.1,.3),1)
        self.assertGreater(s.rigidity(0,.2,1.1,.3),1)

    def test_sine_integral_constant(self):
        self.assertAlmostEqual(s.sine_integral(.3,.3,.2),.2*math.sin(.6),places=15)

    def test_sine_integral_antisymmetry(self):
        self.assertAlmostEqual(s.sine_integral(-.2,.2,1),0,places=15)


class RodControls(unittest.TestCase):
    def test_zero_spin_recovers_stationary(self):
        state=s.solve(0,.3,1.1,.2,.03,16,1,128)
        self.assertAlmostEqual(float(state['lambda_numerical']),math.pi**2/4,places=14)
        self.assertEqual(state['trial_sine_coefficients'],['1','0','0'])

    def test_contraction_denies_outside_domain(self):
        with self.assertRaises(ValueError):s.equilibrium(2,.3,1.1,.2,.03,16)
        with self.assertRaises(ValueError):r.Profile(fixture('2'),'1/6',['.3']*17)

    def test_known_constant_equilibrium(self):
        p=fixture('.3','0');field=r.Profile(p,'0',['0']*17)
        proof=field.equilibrium(64)
        self.assertEqual(F(proof['uniform_profile_error_upper_rad']),0)
        self.assertEqual(field.state(F(1,2),'0')[3].dump(),['0','0'])

    def test_continuous_profile_encloses_independent_shoot(self):
        p=fixture();beta=math.pi/6;state=s.equilibrium(.2,beta,1.1,.2,.03,32)
        field=r.Profile(p,'1/6',state['profile']);eq=field.equilibrium(128)
        tip=s.independent_tip(.2,beta,1.1,.2,.03,256)
        self.assertLessEqual(abs(tip-float(state['profile'][-1])),float(eq['uniform_profile_error_upper_rad'])+1e-12)

    def test_three_sine_bound_encloses_spectral_shoot(self):
        p=fixture();state=s.solve(.2,math.pi/6,1.1,.2,.03,32,1,256)
        proof=r.certify(p,'1/6',state,128,'.005')
        low,high=map(float,proof['spectrum']['lambda_interval']);point=float(state['lambda_numerical'])
        self.assertLessEqual(low,point);self.assertGreaterEqual(high,point)

    def test_nonzero_derivative_rigidity_retained(self):
        p=fixture();state=s.equilibrium(.2,math.pi/6,1.1,.2,.03,16)
        field=r.Profile(p,'1/6',state['profile']);eq=field.equilibrium(64)
        K,Kp,V,z=field.state(F(1,2),eq['uniform_profile_error_upper_rad'])
        self.assertGreater(K.lo,1);self.assertLess(Kp.hi,0)

    def test_strain_screen_refuses_large_preload(self):
        p=fixture('.2','0');p['prestrain_factor']=I('.02')
        proof=r.strain_screen(r.Profile(p,'0',['0']*17),'0','.005')
        self.assertEqual(proof['status'],'FAIL')

    def test_small_strain_screen_is_not_qualification(self):
        p=fixture('.2','0');proof=r.strain_screen(r.Profile(p,'0',['0']*17),'0','.005')
        self.assertEqual(proof['status'],'PASS')
        self.assertIn('not yield',proof['interpretation'])

    def test_mean_extension_cannot_replace_root_strain(self):
        p=fixture('.2','0');p['prestrain_factor']=I('.004')
        proof=r.strain_screen(r.Profile(p,'0',['0']*17),'0','.005')
        self.assertLess(F(proof['tip_extension_over_span_interval'][1]),F('.005'))
        self.assertGreater(F(proof['preload_root_strain_interval'][0]),F('.005'))
        self.assertEqual(proof['status'],'FAIL')

    def test_zero_trial_denied(self):
        p=fixture();field=r.Profile(p,'1/6',['.5']*17)
        with self.assertRaises(ValueError):r.spectral_enclosure(field,'.01',['0','0','0'],'2.5',64)


class AuditControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.card={'geometry':{'span_m':'.7','chord_m':'.8','thickness_m':'.2','root_radius_m':'.1'},
                  'material':{'youngs_modulus_Pa':'20','density_kg_m3':'2'},'criteria':{'max_normal_strain':'.005'}}
        cls.sec={'J_lower_exact':'.003','J_upper_exact':'.00300000001'}
        cls.p={'profile_elements':[8,16],'integration_cells':64,'max_uniform_profile_error_rad':'.01',
               'max_relative_frequency_enclosure_width':'.1','numerical_lambda_control_tolerance':'.00001',
               'max_profile_refinement_gap_rad':'.01','max_relative_frequency_refinement_gap':'.01',
               'independent_BVP_RK4_steps':128,'numerical_BVP_control_tolerance_rad':'.000001',
               'authored_max_abs_normal_strain':'.005','poisson_ratios':['.2'],'rotation_RPM':['.7'],
               'root_pitch_over_pi':['1/6'],'limits':['T2 fixture,not source-blade data']}
        par=r.parameters(cls.card,cls.sec,'.2','.7','1/6');mid=lambda x:(float(x.lo)+float(x.hi))/2
        row={'nu':'.2','rpm':'.7','root_pitch_over_pi':'1/6','parameters':{k:par[k].dump() for k in ['eta','scale','beta','cubic','prestrain_factor']},
             'meshes':[s.solve(mid(par['eta']),math.pi/6,float(par['ratio']),float(par['root']),mid(par['cubic']),n,mid(par['scale']),128) for n in [8,16]]}
        cls.parent=[{'nu':'.2','rpm':'.7','root_pitch_over_pi':'1/6','continuum_model_proof':{'frequency_interval_Hz':['.1','10'],'tip_elastic_twist_interval_rad':['-1','1']}}]
        cls.report={'version':'T2','freeze_sha256':'fixture','source_contract_sha256':'fixture','cases':[row],
                    'empirical_validation':False,'material_parameters_identified':False,'coupled_spinning_blade_model':False,
                    'axial_dynamic_model':False,'physical_operating_points_admitted':False,'control_authority':'none','proof_limits':cls.p['limits']}

    def check(self,report):return audit.check(report,self.card,self.sec,self.p,self.parent)

    def test_distinct_fixture_admitted(self):
        result=self.check(self.report);self.assertEqual(result['status'],'PASS',result['errors'])

    def test_cubic_erased_denied(self):
        bad=deepcopy(self.report);bad['cases'][0]['parameters']['cubic']=['0','0']
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_false_axial_dynamics_denied(self):
        bad=deepcopy(self.report);bad['axial_dynamic_model']=True
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_physical_operation_promotion_denied(self):
        bad=deepcopy(self.report);bad['physical_operating_points_admitted']=True
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_trial_erased_denied(self):
        bad=deepcopy(self.report);bad['cases'][0]['meshes'][-1]['trial_sine_coefficients']=['0','0','0']
        self.assertEqual(self.check(bad)['status'],'FAIL')


if __name__=='__main__':unittest.main()
