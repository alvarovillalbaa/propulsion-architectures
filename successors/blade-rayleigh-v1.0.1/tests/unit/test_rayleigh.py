"""Distinct development geometry/spins, not registered root/response matrix."""
from decimal import Decimal as D,localcontext,getcontext,setcontext,Inexact,ROUND_UP
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import engine as e
import audit
import study

CARD={'geometry':{'span_m':'0.3','chord_m':'0.03','thickness_m':'0.004','root_radius_m':'0.06'},'material':{'youngs_modulus_Pa':'70000000000','density_kg_m3':'2700','qualified_allowable_Pa':None},'criteria':{'min_slenderness':'10','max_deflection_span_fraction':'0.05','max_slope_rad':'0.1','max_normal_strain':'0.005'}}
CASE={'rpm':'720','harmonic':2,'zeta_ref':'0.03','load_shape':'triangular','variant':'full_rayleigh'}

class RayleighTests(unittest.TestCase):
    def test_four_point_kinetic_identity(self):
        chord,thick,rho,omega,theta,rate=.03,.004,2700.,7.,.02,.003
        kinetic=0.
        for y in (-chord/(2*math.sqrt(3)),chord/(2*math.sqrt(3))):
            for z in (-thick/(2*math.sqrt(3)),thick/(2*math.sqrt(3))):
                v=(-omega*y-z*rate*math.cos(theta),-omega*z*math.sin(theta),-z*rate*math.sin(theta))
                kinetic+=rho*chord*thick/8*sum(x*x for x in v)
        Iy=chord*thick**3/12;Iz=thick*chord**3/12
        expected=rho*(Iz*omega**2+Iy*(rate**2+omega**2*math.sin(theta)**2))/2
        self.assertAlmostEqual(kinetic,expected,places=17)
    def test_exact_rotary_forms_and_sign(self):
        with localcontext(e.base.context()):
            B,G,M,S,MT,GE=e.fe_matrices(D('.2'),D('.001'),4,'full_rayleigh');x=[]
            for i in range(1,5):s=D(i)/4;x.extend((s*s,2*s))
            q=lambda A:e.modal.dot(x,e.modal.product(A,x))
            self.assertLess(abs(q(S)-D(4)/3),D('1e-70'))
            self.assertLess(abs(q(MT)-q(M)-D('.001')*q(S)),D('1e-70'))
            self.assertLess(abs(q(GE)-q(G)+D('.001')*q(S)),D('1e-70'))
            _,_,_,_,_,ablation=e.fe_matrices(D('.2'),D('.001'),4,'rotary_mass_only');self.assertEqual(q(ablation),q(G))
    def test_independent_exact_slope_matrix(self):
        _,B,G,M,S,MT,GE=e.exact_matrices(F(1,5),F(1,1000),4,'full_rayleigh')
        self.assertEqual(S[0][0],F(4,3));self.assertEqual(MT[0][0],F(1,5)+F(1,750));self.assertEqual(GE[0][0],F(1,3)-F(1,750))
    def test_zero_rotary_limit_preserves_parent(self):
        with localcontext(e.base.context()):
            eta=D('.2');B,G,M,S,MT,GE=e.fe_matrices(eta,D(0),4,'full_rayleigh')
            self.assertEqual(MT,M);self.assertEqual(GE,G)
    def test_matched_dynamic_bases(self):
        a=e.forced_FE(CARD,CASE,'12',8);b=e.forced_polynomial(CARD,CASE,'12',12)
        with localcontext(e.base.context()):
            self.assertLess(audit.probe_gap(a,b),D('1e-4'))
            self.assertLess(a['power_relative_gap'],D('1e-35'))
            self.assertLess(a['energy_decomposition_J']['section_spin_potential'],0)
            self.assertGreater(a['energy_decomposition_J']['rotary_kinetic'],0)
    def test_mass_only_spin_part_zero(self):
        case=dict(CASE,variant='rotary_mass_only');out=e.forced_FE(CARD,case,'12',4)
        self.assertEqual(out['energy_decomposition_J']['section_spin_potential'],0)
    def test_reconstructed_dynamic_weak_form(self):
        with localcontext(e.base.context()):
            p=e.base.physical(CARD,'720',2,'.03','12');t=e.dec(e.tau(CARD));n=4
            B,G,M,S,MT,GE=e.fe_matrices(p['eta'],t,n,'full_rayleigh')
            A=[{j:e.base.Z(v+p['kappa']*GE[i].get(j,D(0))-p['drive2']*MT[i].get(j,D(0)),p['gamma']*MT[i].get(j,D(0))) for j,v in row.items()} for i,row in enumerate(B)]
            u=e.base.band_solve(A,[p['force_scale']*v for v in e.base.load(n,'triangular')])
            q,residual=audit.field(u,n,p,'triangular',t,'full_rayleigh')
            self.assertLess(residual,D('1e-35'))
            self.assertTrue(all(v>0 for v in q))
    def test_inertia_counts_and_independent_spectrum(self):
        a=e.fe_roots(CARD,3,8,'full_rayleigh','2400');b=e.polynomial_roots(CARD,3,12,'full_rayleigh','2400')
        self.assertEqual(a['crossings_count_with_multiplicity'],b['crossings_count_with_multiplicity'])
        with localcontext(e.base.context()):
            self.assertTrue(all(audit.gap(x['rpm'],y['rpm'])<D('1e-4') for x,y in zip(a['roots'],b['roots'])))
    def test_rational_bounds_and_final_outward_rounding(self):
        lower,upper=e.squared_bounds([(F(1),[(F(0),F(0)),(F(0),F(0)),(F(3),F(4))])])
        self.assertEqual(lower,[F(25),F(100),F(100)]);self.assertEqual(lower,upper)
        self.assertLessEqual(e.directed(F(2))**2,F(2));self.assertGreaterEqual(e.directed(F(2),True)**2,F(2))
        self.assertLessEqual(e.rounded(F(1,3)),F(1,3));self.assertGreaterEqual(e.rounded(F(1,3),True),F(1,3))
    def test_large_finite_field_remains_outside(self):
        with localcontext(e.base.context()):
            rows=e.regimes(CARD,'720',[(F(1),[(F(0),F(0)),(F(0),F(0)),(F(1),F(0))])])
            self.assertTrue(all(r['status']=='OUTSIDE_AUTHORED_LINEAR_REGIME' for r in rows))
    def test_private_context(self):
        expected=e.forced_polynomial(CARD,CASE,'12',4);old=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().rounding=ROUND_UP;getcontext().traps[Inexact]=True
            self.assertEqual(study.encoded(e.forced_polynomial(CARD,CASE,'12',4)),study.encoded(expected));self.assertEqual(getcontext().prec,8)
        finally:setcontext(old)
    def test_strict_json_sources_and_unknown_variant(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)
        with self.assertRaises(ValueError):e.modeflag('bad')
        _,p,prior,_=study.sources();self.assertEqual(len(study.cases(p,prior)),72)

if __name__=='__main__':unittest.main()
