"""Exact enclosure predicates on actual saved field expansions, no sqrt needed."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[4]
STAGE=OWNER/'successors/blade-rayleigh-v1.0.1';sys.path.insert(0,str(STAGE))
import study
import engine

def extrema(pieces):
    lower=[F(0)]*3;upper=[F(0)]*3
    for h,coefficients in pieces:
        a=coefficients
        for rank in range(3):
            n=len(a)-1
            control=[tuple(sum((a[j][c]*F(comb(k,j),comb(n,j)) for j in range(k+1)),F(0)) for c in (0,1)) for k in range(n+1)]
            upper[rank]=max(upper[rank],*(x*x+y*y for x,y in control))
            for x in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
                r,i=(sum((v[c]*x**j for j,v in enumerate(a)),F(0)) for c in (0,1))
                lower[rank]=max(lower[rank],r*r+i*i)
            a=[tuple(j*v[c]/h for c in (0,1)) for j,v in enumerate(a) if j] or [(F(0),F(0))]
    return lower,upper

def main():
    card,_,_,_=study.checked('2b4202dca8a6c7d739c2dd612d4bbe3f99f8f411a181c9186058ece782b069d2')
    primary=study.load((STAGE/'results/study.json').read_bytes());audit=study.load((STAGE/'results/independent.json').read_bytes())
    g,m=card['geometry'],card['material'];L,t,r0=(F(g[k]) for k in ('span_m','thickness_m','root_radius_m'))
    E,rho=F(m['youngs_modulus_Pa']),F(m['density_kg_m3']);eta=r0/L;pi=engine.spectral.PI
    basis=engine.spectral.exact_matrices(24,eta)[0];predicates=0;errors=[]
    for row,reference in zip(primary['responses'],audit['response_references']):
        assert row['case']==reference['case'];h=F(1,64);v=[(F(0),F(0))]*2+[tuple(map(F,x)) for x in row['meshes']['64']['vector']]
        H=[[F(1),F(0),F(-3),F(2)],[F(0),h,-2*h,h],[F(0),F(0),F(3),F(-2)],[F(0),F(0),-h,h]]
        pieces=[(h,[tuple(sum((v[2*e+j][c]*H[j][k] for j in range(4)),F(0)) for c in (0,1)) for k in range(4)]) for e in range(64)]
        a=[tuple(map(F,x)) for x in reference['orders']['24']['coefficients']]
        polynomial=[tuple(sum((a[j][c]*basis[j][k] for j in range(24) if k<len(basis[j])),F(0)) for c in (0,1)) for k in range(26)]
        omega=F(row['case']['rpm'])*2*pi/60;axial=rho*omega**2*L**2*(eta+F(1,2))/E
        for kind,field,regimes in (('FE64',pieces,row['meshes']['64']['regime_by_force']),('polynomial24',[(F(1),polynomial)],reference['orders']['24']['regime_by_force'])):
            lo,hi=extrema(field)
            for rr in regimes:
                force=F(rr['force_N'])
                for rank,key in enumerate(('deflection_span_fraction','slope_rad','total_normal_strain')):
                    b=rr['bounds'][key];factor=force if rank<2 else force*t/(2*L);lower=F(b['lower']);upper=F(b['upper'])-(axial if rank==2 else 0)
                    for label,condition in (('lower',lower>=0 and (lower/factor)**2<=lo[rank]),('upper',upper>=0 and (upper/factor)**2>=hi[rank])):
                        predicates+=1
                        if not condition:errors.append({'case':row['case'],'basis':kind,'force_N':str(force),'metric':key,'bound':label})
    # Exact model coercivity guard from S<=Kb/2 and nonnegative centrifugal G.
    kappa=12*rho*(F(3000)*2*pi/60)**2*L**4/(E*t*t);guard=1-kappa*engine.tau(card)/2
    assert guard>0
    out={'status':'PASS' if not errors else 'FAIL','finite_field_predicates':predicates,'errors':errors,'fields_checked':144,
         'exact_full_model_coercivity_lower_multiplier':str(guard),'coercivity_scope':'Using S<=Kb/2,G>=0,the full model K>=guard*Kb throughout0..3000RPM at recorded parameters. No forced-response error or continuum root-count theorem follows.',
         'primary_sha256':study.sha((STAGE/'results/study.json').read_bytes()),'independent_sha256':study.sha((STAGE/'results/independent.json').read_bytes()),'empirical_validation':False,'control_authority':'none'}
    study.exclusive(Path(__file__).parent/'blade-rayleigh-exact-bounds.json',out);print(out['status'],predicates,'finite-field predicates; positive exact coercivity guard')
    if errors:raise SystemExit(1)
if __name__=='__main__':main()
