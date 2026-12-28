"""T1 exact inertia/energy checks;T2 authored constant-coefficient two-field rods."""
from fractions import Fraction as F
from copy import deepcopy
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import dynamics as d
import reference as r
from upstream import I
import upstream
import audit


class ExactControls(unittest.TestCase):
    def test_inertia_diagonal(self):
        self.assertEqual(r.inertia([['2','0'],['0','5']],'3',[1,1]),1)

    def test_inertia_coupled_known_roots(self):
        A=[['2','1'],['1','2']]
        self.assertEqual(r.inertia(A,'0',[1,1]),0)
        self.assertEqual(r.inertia(A,'1.5',[1,1]),1)
        self.assertEqual(r.inertia(A,'4',[1,1]),2)

    def test_zero_leading_minor_withheld(self):
        with self.assertRaises(ValueError):r.inertia([['0','1'],['1','0']],0,[1,1])

    def test_nonsymmetry_denied(self):
        with self.assertRaises(ValueError):r.inertia([['2','1'],['0','2']],0,[1,1])

    def test_massless_pencil(self):
        A=[['4','1'],['1','2']]
        root=F(7,4)
        self.assertEqual(r.inertia(A,root-F(1,100),[0,1]),0)
        self.assertEqual(r.inertia(A,root+F(1,100),[0,1]),1)

    def test_false_eigenpoint_denied(self):
        with self.assertRaises(ArithmeticError):r.enclose([['2','0'],['0','4']],'3',0,[1,1],'1e-8')

    def test_exact_rounded_matrix_interval(self):
        p=r.enclose([['2','0'],['0','4']],'2',0,[1,1],'1e-8')
        self.assertLess(F(p['lambda_interval_exact'][0]),2)
        self.assertGreater(F(p['lambda_interval_exact'][1]),2)

    def test_mass_normalized_hessian_identity(self):
        chi,h,k,vp,tp=map(F,['13','.02','1.4','.3','-.2'])
        original=chi*(vp+h*tp)**2+k*tp*tp
        expanded=chi*vp*vp+2*chi*h*vp*tp+(k+chi*h*h)*tp*tp
        self.assertEqual(original,expanded)

    def test_bareiss_three_by_three_mixed_signature(self):
        A=[['2','1','0'],['1','-3','1'],['0','1','4']]
        numeric=d.jacobi([[float(x) for x in row] for row in A])
        self.assertEqual(r.inertia(A,0,[1]*3),sum(v[0]<0 for v in numeric))


class ConstantField:
    def __init__(self,chi=13,h=.03,k=1.4,potential=.07):self.chi,self.h,self.k,self.potential=chi,h,k,potential
    def state(self,s):return self.chi,self.chi*self.h,self.k+self.chi*self.h*self.h,self.potential,self.k


class RodControls(unittest.TestCase):
    def test_two_by_two_jacobi_oracle(self):
        roots=d.jacobi([[2.0,1.0],[1.0,2.0]])
        self.assertAlmostEqual(roots[0][0],1,places=13);self.assertAlmostEqual(roots[1][0],3,places=13)

    def test_quadrature_constant_rod_oracle(self):
        f=ConstantField();K,S=d.assemble(f,3,128)
        for i in range(3):
            w=(2*i+1)*math.pi/2
            self.assertAlmostEqual(K[i][i],f.chi*w*w,places=10)
            self.assertAlmostEqual(K[i][3+i],f.chi*f.h*w*w,places=10)
            self.assertAlmostEqual(K[3+i][3+i],(f.k+f.chi*f.h*f.h)*w*w+f.potential,places=10)

    def test_independent_quadratures(self):
        K,S=d.assemble(ConstantField(),4,128);G,T=d.assemble(ConstantField(),4,128,True)
        self.assertLess(max(abs(a-b) for x,y in zip(K,G) for a,b in zip(x,y)),1e-10)

    def test_analytic_coupled_spectrum(self):
        f=ConstantField();K,S=d.assemble(f,4,128);out=d.jacobi(K)
        expected=[]
        for i in range(4):
            w=((2*i+1)*math.pi/2)**2;a=f.chi*w;c=(f.k+f.chi*f.h*f.h)*w+f.potential;b=f.chi*f.h*w
            expected.extend([(a+c-math.sqrt((a-c)**2+4*b*b))/2,(a+c+math.sqrt((a-c)**2+4*b*b))/2])
        for x,y in zip(out,sorted(expected)):self.assertAlmostEqual(x[0],y,places=9)

    def test_paired_schur_softening(self):
        K,S=d.assemble(ConstantField(),4,128);out=d.solve(K,S,4)
        self.assertLess(float(out['coupled_roots'][0]['lambda_numerical']),float(out['massless_finite_Schur_lambda1_numerical']))

    def test_zero_coupling_equality(self):
        K,S=d.assemble(ConstantField(h=0),4,128);out=d.solve(K,S,4)
        self.assertAlmostEqual(float(out['coupled_roots'][0]['lambda_numerical']),float(out['massless_finite_Schur_lambda1_numerical']),places=11)

    def test_exact_inertia_matches_independent_analytic_order(self):
        K,S=d.assemble(ConstantField(),4,128);out=d.solve(K,S,4)
        for i,row in enumerate(out['coupled_roots']):
            proof=r.enclose(out['matrix'],row['lambda_numerical'],i,[1]*8,'1e-8')
            self.assertEqual(proof['inertia_at_endpoints'],[i,i+1])

    def test_outer_product_gauss_route(self):
        class Primitive:
            def state(self,s):return 13,.03,1.4,.07
        K,S=d.assemble(ConstantField(),4,128);independent=r.independent_matrix(Primitive(),4,128)
        self.assertLess(max(abs(x-y) for a,b in zip(K,independent) for x,y in zip(a,b)),1e-10)

    def test_declared_continuum_ratio_guards(self):
        card={'geometry':{'span_m':'.7','chord_m':'.8','thickness_m':'.2','root_radius_m':'.1'},
              'material':{'youngs_modulus_Pa':'20','density_kg_m3':'2'}}
        section={'J_lower_exact':'.003','J_upper_exact':'.00300000001'}
        par=r.old.parameters(card,section,'.2','.7','1/6')
        parent={'source_profile':['.4','.5','.4'],'authored_strain_screen_status':'PASS',
                'continuum_model_proof':{'spectrum':{'lambda_interval':['2','3']},'equilibrium':{'uniform_profile_error_upper_rad':'.0001'},'frequency_interval_Hz':['1','2']}}
        out=r.continuum(par,parent,'1/6',card,section,'.2')
        self.assertTrue(out['strict_softening_proved'])
        self.assertLess(F(out['frequency_ratio_to_parent_interval'][0]),1)
        self.assertEqual(out['frequency_ratio_to_parent_interval'][1],'1')
        parent['continuum_model_proof']['spectrum']['lambda_interval'][1]='10000'
        with self.assertRaises(ValueError):r.continuum(par,parent,'1/6',card,section,'.2')

    def test_continuum_zero_coupling_is_exact(self):
        card={'geometry':{'span_m':'.7','chord_m':'.8','thickness_m':'.2','root_radius_m':'.1'},
              'material':{'youngs_modulus_Pa':'20','density_kg_m3':'2'}}
        section={'J_lower_exact':'.003','J_upper_exact':'.00300000001'}
        par=r.old.parameters(card,section,'.2','.7','0')
        parent={'source_profile':['0','0','0'],'authored_strain_screen_status':'FAIL',
                'continuum_model_proof':{'spectrum':{'lambda_interval':['2','3']},'equilibrium':{'uniform_profile_error_upper_rad':'0'},'frequency_interval_Hz':['1','2']}}
        out=r.continuum(par,parent,'0',card,section,'.2')
        self.assertEqual(out['frequency_ratio_to_parent_interval'],['1','1'])
        self.assertFalse(out['strict_softening_proved'])
        self.assertEqual(out['parent_authored_strain_screen'],'FAIL')


class AuditControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.card={'geometry':{'span_m':'.7','chord_m':'.8','thickness_m':'.2','root_radius_m':'.1'},
                  'material':{'youngs_modulus_Pa':'20','density_kg_m3':'2'},'criteria':{'max_normal_strain':'.005'}}
        cls.section={'J_lower_exact':'.003','J_upper_exact':'.00300000001'}
        par=upstream.parameters(cls.card,cls.section,'.2','.7','1/6');mid=lambda x:(float(x.lo)+float(x.hi))/2
        source=upstream.solver.solve(mid(par['eta']),math.pi/6,float(par['ratio']),float(par['root']),mid(par['cubic']),16,mid(par['scale']),128)
        oldproof=upstream.reference.certify(par,'1/6',source,64,'.005')
        cls.parent=[{'nu':'.2','rpm':'.7','root_pitch_over_pi':'1/6','source_profile':source['profile'],
                     'continuum_model_proof':oldproof,'authored_strain_screen_status':oldproof['strain_screen']['status']}]
        field=d.Coefficients(source['profile'],mid(par['eta']),float(par['ratio']),float(par['root']),mid(par['cubic']),mid(par['chi']),float(par['d']))
        K,Q=d.assemble(field,3,64);spaces=[]
        for m in [2,3]:
            a,b=d.subspace(K,Q,m,3);spaces.append(d.solve(a,b,m))
        params={k:par[k].dump() for k in ['eta','scale','cubic','chi']};params['d_exact']=str(par['d'])
        cls.report={'version':'T2','freeze_sha256':'fixture','source_contract_sha256':'fixture','parent_study_sha256':'fixture',
                    'cases':[{'nu':'.2','rpm':'.7','root_pitch_over_pi':'1/6','parameters':params,'spaces':spaces}],
                    'axial_inertia_retained':True,'reference_load_feedback_retained':False,'full_rotor_model':False,
                    'empirical_validation':False,'material_parameters_identified':False,'physical_operating_points_admitted':False,
                    'control_authority':'none','proof_limits':['T2 distinct rod fixture']}
        cls.p={'basis_orders':[2,3],'reference_Gauss_cells':64,'matrix_eigenvalue_relative_radius':'1e-8',
               'vector_norm_tolerance':'1e-12','relative_eigenvector_residual_tolerance':'1e-7',
               'nested_Ritz_absolute_tolerance':'1e-6','independent_matrix_scaled_tolerance':'1e-5',
               'poisson_ratios':['.2'],'rotation_RPM':['.7'],'root_pitch_over_pi':['1/6'],'limits':cls.report['proof_limits']}

    def check(self,report):return audit.check(report,self.card,self.section,self.p,self.parent)

    def test_fixture_is_admitted(self):
        out=self.check(self.report);self.assertEqual(out['status'],'PASS',out['errors'])

    def test_axial_stiffness_parameter_forged(self):
        bad=deepcopy(self.report);bad['cases'][0]['parameters']['chi']=['0','0']
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_matrix_entry_forged(self):
        bad=deepcopy(self.report);bad['cases'][0]['spaces'][-1]['matrix'][0][0]='100000'
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_vector_forged(self):
        bad=deepcopy(self.report);bad['cases'][0]['spaces'][-1]['coupled_roots'][0]['vector'][0]='1'
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_physical_admission_promoted(self):
        bad=deepcopy(self.report);bad['physical_operating_points_admitted']=True
        self.assertEqual(self.check(bad)['status'],'FAIL')

    def test_erased_case_denied(self):
        bad=deepcopy(self.report);bad['cases']=[]
        self.assertEqual(self.check(bad)['status'],'FAIL')


if __name__=='__main__':unittest.main()
