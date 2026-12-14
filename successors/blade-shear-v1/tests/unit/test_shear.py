"""Distinct numerical fixtures,not the registered source-card sweep."""
from decimal import Decimal as D,localcontext,getcontext,setcontext,Inexact,ROUND_UP
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import engine as e
import independent
import audit
import study
CARD={'geometry':{'span_m':'0.3','chord_m':'0.03','thickness_m':'0.004','root_radius_m':'0.06'},'material':{'youngs_modulus_Pa':'70000000000','density_kg_m3':'2700','qualified_allowable_Pa':None},'criteria':{'min_slenderness':'10','max_deflection_span_fraction':'0.05','max_slope_rad':'0.1','max_normal_strain':'0.005'}}
CASE={'rpm':'720','harmonic':2,'zeta_ref':'0.03','load_shape':'triangular','nu':'0.3'}

class ShearTests(unittest.TestCase):
    def test_compatible_zero_shear_cubic(self):
        with localcontext(e.z.context()):
            K,M,G,forms,free=e.fe_matrices(D('.2'),D('.001'),D(1000),4);x=[]
            for gi in free:
                node,kind=divmod(gi,4);s=D(node)/4
                x.append(s**3 if kind==0 else 3*s*s if kind in (1,2) else 3*(s+D(1)/8)**2)
            q=lambda A:e.dot(x,e.mv(A,x))
            self.assertLess(abs(q(forms['shear'])),D('1e-65'));self.assertLess(abs(q(forms['bending'])-12),D('1e-65'));self.assertLess(abs(q(forms['rotation'])-D(9)/5),D('1e-65'))
    def test_root_displacement_slope_is_free(self):
        with localcontext(e.z.context()):
            _,_,_,forms,free=e.fe_matrices(D('.2'),D('.001'),D(1000),4);x=[]
            for gi in free:
                node,kind=divmod(gi,4);x.append(D(node)/4 if kind==0 else D(1) if kind==1 else D(0))
            self.assertEqual(free[0],1);self.assertLess(abs(e.dot(x,e.mv(forms['shear'],x))-1),D('1e-65'))
    def test_static_tips_and_root_shear(self):
        with localcontext(e.z.context()):
            p=e.z.physical(CARD,'0',1,'0','12');tf,sf=e.parameters(CARD,'0.3','0.8');tau,sigma=e.dec(tf),e.dec(sf);K,M,_,_,free=e.fe_matrices(p['eta'],tau,sigma,4)
            for shape,bend,shear in (('uniform',D(1)/8,D(1)/2),('triangular',D(22)/120,D(2)/3)):
                x=e.solve_factor(e.factor(K,M,D(0)),[p['force_scale']*v for v in e.load(4,shape)]);tip=x[free.index(16)]
                self.assertLess(abs(tip-p['force_scale']*(bend+shear/sigma)),D('1e-60'))
                self.assertLess(abs(x[0]-p['force_scale']/sigma),D('1e-60'))
    def test_high_shear_stiffness_has_no_static_locking(self):
        with localcontext(e.z.context()):
            p=e.z.physical(CARD,'0',1,'0','12');K,M,_,_,free=e.fe_matrices(p['eta'],D('.00001'),D('1e12'),2)
            x=e.solve_factor(e.factor(K,M,D(0)),[p['force_scale']*v for v in e.load(2,'uniform')]);tip=x[free.index(8)]
            self.assertLess(abs(tip/(p['force_scale']/8)-1),D('1e-10'))
    def test_exact_global_first_forms(self):
        _,_,_,_,q=independent.matrices(F(1,5),F(1,1000),F(1000),4)
        self.assertEqual(q['translation'][0][0],F(1,3));self.assertEqual(q['rotation'][4][4],F(1,3));self.assertEqual(q['shear'][0][0],1);self.assertEqual(q['shear'][0][4],F(-1,2));self.assertEqual(q['bending'][4][4],1)
    def test_dynamic_bases_and_field_readback(self):
        a=e.fe_response(CARD,CASE,'12',8,'0.8');b=independent.response(CARD,CASE,'12',12,'0.8')
        with localcontext(e.z.context()):
            self.assertLess(audit.probes(a,b,'probes_u'),D('1e-4'));self.assertLess(audit.probes(a,b,'probes_psi'),D('1e-4'));self.assertLess(a['power_relative_gap'],D('1e-35'))
            p=e.z.physical(CARD,'720',2,'.03','12');tf,sf=e.parameters(CARD,'0.3','0.8');t,s=e.dec(tf),e.dec(sf);K,M,G,_,_=e.fe_matrices(p['eta'],t,s,4);A=[{j:e.z.Z(v+p['kappa']*G[i][j]-p['drive2']*M[i][j],p['gamma']*M[i][j]) for j,v in row.items()} for i,row in enumerate(K)]
            x=e.complex_solve(A,[p['force_scale']*v for v in e.load(4,'triangular')]);q,res=audit.field_readback(x,4,p,s,t,'triangular');self.assertLess(res,D('1e-35'));self.assertTrue(all(v>0 for v in q.values()))
    def test_crossing_count_two_bases(self):
        a=e.fe_roots(CARD,'0.3','0.8',8,3,'2400');b=independent.roots(CARD,'0.3','0.8',12,3,'2400');self.assertEqual(a['crossings_count_with_multiplicity'],b['crossings_count_with_multiplicity'])
        with localcontext(e.z.context()):self.assertTrue(all(audit.gap(x['rpm'],y['rpm'])<D('1e-4') for x,y in zip(a['roots'],b['roots'])))
    def test_shear_criteria_use_rotation_gradient(self):
        with localcontext(e.z.context()):
            fields=[(F(1),[(F(0),F(0)),(F(1),F(0))],[(F(0),F(0))])];rows=e.shear_regimes(CARD,'720',fields)
            self.assertEqual(rows[0]['bounds']['mean_shear_strain']['lower'],1);self.assertEqual(rows[0]['status'],'OUTSIDE_AUTHORED_LINEAR_REGIME');self.assertEqual(rows[0]['bounds']['total_normal_strain']['lower'],0)
    def test_private_context(self):
        expected=independent.response(CARD,CASE,'12',4,'0.8');old=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().rounding=ROUND_UP;getcontext().traps[Inexact]=True
            self.assertEqual(study.encoded(independent.response(CARD,CASE,'12',4,'0.8')),study.encoded(expected));self.assertEqual(getcontext().prec,8)
        finally:setcontext(old)
    def test_invalid_shear_parameters(self):
        for nu,k in (('0.5','0.8'),('-1','0.8'),('0.3','0'),('0.3','2')):
            with self.assertRaises(ValueError):e.parameters(CARD,nu,k)
    def test_strict_json_and_sources(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)
        _,p,prior=study.sources();self.assertEqual(len(study.cases(p,prior)),84)
if __name__=='__main__':unittest.main()
