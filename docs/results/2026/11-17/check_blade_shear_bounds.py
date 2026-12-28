"""Independent rational envelope predicates on saved two-field expansions."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[4];STAGE=OWNER/'successors/blade-shear-v1';sys.path.insert(0,str(STAGE))
import study
import engine
def derivative(a,h):return [tuple(j*v[c]/h for c in (0,1)) for j,v in enumerate(a) if j] or [(F(0),F(0))]
def extrema(pieces):
    lower=[F(0)]*5;upper=[F(0)]*5
    for h,u,psi in pieces:
        du=derivative(u,h);dp=derivative(psi,h);shear=[tuple((du[j][c] if j<len(du) else 0)-(psi[j][c] if j<len(psi) else 0) for c in (0,1)) for j in range(max(len(du),len(psi)))]
        for rank,a in enumerate((u,du,psi,shear,dp)):
            n=len(a)-1;control=[tuple(sum((a[j][c]*F(comb(k,j),comb(n,j)) for j in range(k+1)),F(0)) for c in (0,1)) for k in range(n+1)]
            upper[rank]=max([upper[rank],*[x*x+y*y for x,y in control]])
            for x in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
                r,i=(sum((v[c]*x**j for j,v in enumerate(a)),F(0)) for c in (0,1));lower[rank]=max(lower[rank],r*r+i*i)
    return lower,upper
def main():
    card,_,_=study.checked('412bf3f6d51e203eaee4a410c61af0bc18f401fe4dcfaed97b1ffd7547f1d0e1');primary=study.load((STAGE/'results/study.json').read_bytes());audit=study.load((STAGE/'results/independent.json').read_bytes());g,m=card['geometry'],card['material'];L,t,r0=(F(g[k]) for k in ('span_m','thickness_m','root_radius_m'));E,rho=F(m['youngs_modulus_Pa']),F(m['density_kg_m3']);eta=r0/L;pi=engine.r.spectral.PI
    basis=[p[1:] for p in engine.r.spectral.exact_matrices(24,eta)[0]];predicates=0;errors=[]
    for row,ref in zip(primary['responses'],audit['response_references']):
        assert row['case']==ref['case'];h=F(1,64);free=[i for i in range(259) if i not in (0,2)];v=[(F(0),F(0))]*259
        for i,a in zip(free,row['meshes']['64']['vector']):v[i]=tuple(map(F,a))
        U=[[F(1),F(0),F(-3),F(2)],[F(0),h,-2*h,h],[F(0)],[F(0)],[F(0),F(0),F(3),F(-2)],[F(0),F(0),-h,h],[F(0)]]
        P=[[F(0)],[F(0)],[F(1),F(-3),F(2)],[F(0),F(4),F(-4)],[F(0)],[F(0)],[F(0),F(-1),F(2)]]
        cells=[(h,*[[tuple(sum((v[4*e+j][c]*H[j][k] for j in range(7) if k<len(H[j])),F(0)) for c in (0,1)) for k in range(degree)] for H,degree in ((U,4),(P,3))]) for e in range(64)]
        a=[tuple(map(F,v)) for v in ref['orders']['24']['coefficients']];polys=[[tuple(sum((a[offset+j][c]*basis[j][k] for j in range(24) if k<len(basis[j])),F(0)) for c in (0,1)) for k in range(25)] for offset in (0,24)]
        omega=F(row['case']['rpm'])*2*pi/60;axial=rho*omega**2*L**2*(eta+F(1,2))/E
        for kind,pieces,regimes in (('FE64',cells,row['meshes']['64']['regime_by_force']),('polynomial24',[(F(1),*polys)],ref['orders']['24']['regime_by_force'])):
            lo,hi=extrema(pieces)
            for rr in regimes:
                force=F(rr['force_N'])
                for rank,key in enumerate(('deflection_span_fraction','slope_rad','section_rotation_rad','mean_shear_strain','total_normal_strain')):
                    b=rr['bounds'][key];factor=force*(t/(2*L) if rank==4 else 1);lower=F(b['lower']);upper=F(b['upper'])-(axial if rank==4 else 0)
                    for label,condition in (('lower',lower>=0 and (lower/factor)**2<=lo[rank]),('upper',upper>=0 and (upper/factor)**2>=hi[rank])):
                        predicates+=1
                        if not condition:errors.append({'case':row['case'],'basis':kind,'force_N':str(force),'metric':key,'bound':label})
    kappa=12*rho*(F(3000)*2*pi/60)**2*L**4/(E*t*t);guard=1-kappa*engine.r.tau(card)/2;assert guard>0
    result={'status':'PASS' if not errors else 'FAIL','exact_field_predicates':predicates,'fields_checked':168,'errors':errors,'exact_positive_stiffness_multiplier':str(guard),'coercivity_scope':'Since psi(0)=0,integral psi^2<=integral psi_s^2/2. K>=guard*bending+sigma*shear+kappa*tension,positive under u(0)=psi(0)=0 for all recorded nu. This is model coercivity,not a continuum crossing-count or response-error theorem.','primary_sha256':study.sha((STAGE/'results/study.json').read_bytes()),'independent_sha256':study.sha((STAGE/'results/independent.json').read_bytes()),'empirical_validation':False,'control_authority':'none'}
    study.exclusive(Path(__file__).parent/'blade-shear-exact-bounds.json',result);print(result['status'],predicates,'exact field predicates;positive model stiffness guard')
    if errors:raise SystemExit(1)
if __name__=='__main__':main()
