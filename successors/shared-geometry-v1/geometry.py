"""Shared dimensional sensitivities of exposed beam and torsion observables."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path

p=Path(__file__).resolve().parent.parent/'torsion-observation-v1/observe.py'
spec=importlib.util.spec_from_file_location('geometry_parent_torsion',p)
torsion=importlib.util.module_from_spec(spec);spec.loader.exec_module(torsion)
e=torsion.parent.e
DIMENSIONS=('span_m','thickness_m','chord_m','root_radius_m')


def dec(x):
    x=F(x);return D(x.numerator)/D(x.denominator)


def flap_row(s,u,v):
    """Log derivatives in L,t,c,r0; u and v differentiate tau and eta."""
    s,u,v=map(F,(s,u,v))
    return [F(-2)+2*s-2*u-v,F(1)-2*s+2*u,F(0),v]


def fe_geometry(card,nu,kappa_s,source):
    with localcontext(torsion.context()):
        n,h=source['elements'],source['harmonic']
        eta,_,_=e.r.spectral.physical(card,'3000');tau,sigma=e.parameters(card,nu,kappa_s)
        K,M,G,forms,_=e.fe_matrices(dec(eta),dec(tau),dec(sigma),n)
        extra=e.fe_matrices(dec(eta)+1,dec(tau),dec(sigma),n)[3]['tension']
        Teta=[{j:extra[i][j]-a for j,a in row.items()} for i,row in enumerate(forms['tension'])]
        H=[{j:h*h*M[i][j]-G[i][j] for j in row} for i,row in enumerate(K)]
        x=list(map(D,source['vector']));elastic=e.dot(x,e.mv(K,x));den=e.dot(x,e.mv(H,x))
        rotation=e.dot(x,e.mv(forms['rotation'],x));hub=e.dot(x,e.mv(Teta,x))
        s=dec(sigma)*e.dot(x,e.mv(forms['shear'],x))/(2*elastic)
        u=-dec(tau)*(h*h+1)*rotation/(2*den);v=dec(eta)*hub/(2*den)
        return dict(nu=nu,harmonic=h,elements=n,s_exact=str(F(s)),u_exact=str(F(u)),v_exact=str(F(v)),
                    geometry_row_exact=list(map(str,flap_row(s,u,v))),denominator=str(den),
                    reconstruction='Exposed parent eigenvector;no new FE eigen solve')


def torsion_shape(card,terms):
    if type(terms) is not int or not 2<=terms<=256:raise ValueError('bounded series order required')
    c,t,_,_=torsion.geometry(card)
    with localcontext(torsion.context()):
        pi=dec(torsion.PI);r=dec(t/c);S=D(0);X=D(0)
        for k in range(terms):
            n=2*k+1;x=D(n)*pi/(2*r);z=(-2*x).exp()
            S+=(1-z)/(1+z)/D(n**5)
            X+=4*x*z/(1+z)**2/D(n**5)
        a=192*r/pi**5;bracket=1-a*S
        T=1-dec(t*t/(c*c+t*t))-a*(S-X)/(2*bracket)
        return dict(terms=terms,thickness_log_derivative_exact=str(F(T)),
                    geometry_row_exact=['-1',str(F(T)),str(-F(T)),'0'],
                    scope='Point derivative of truncated Saint-Venant series;not physical uncertainty')


def mm(A,B):
    return [[sum((a*b for a,b in zip(row,col)),F(0)) for col in zip(*B)] for row in A]


def profile(name,budget):
    q=F(budget)
    if q<0:raise ValueError('nonnegative geometry budget required')
    if name=='exact_geometry':return [[],[],[],[]],[]
    if name=='common_scale':return [[F(1)] for _ in range(4)],[q]
    if name=='independent_dimensions':return [[F(i==j) for j in range(4)] for i in range(4)],[q]*4
    if name=='common_scale_plus_shape':return [[F(1),F(0),F(0),F(0)],[F(1),F(1),F(0),F(0)],[F(1),F(0),F(1),F(0)],[F(1),F(0),F(0),F(1)]],[q]*4
    raise ValueError('unknown authored geometry profile')


def design(s2,s3,nu,H,epsilons,profiles):
    a,b=F(s2),F(s3);nu=F(nu);delta=b-a
    if not delta:raise ValueError('distinct flap material sensitivities required')
    J=[[F(1,2)-s,s,s] for s in (a,b)]+[[F(0),F(1,2),F(0)]]
    inverse=[[2*b/delta,-2*a/delta,F(0)],[F(0),F(0),F(2)],[(2*b-1)/delta,(1-2*a)/delta,F(-2)]]
    H=[[F(v) for v in row] for row in H]
    nuisance=[[-v for v in row] for row in mm(inverse,H)]
    full=[[row[0],row[1],F(-1,2),row[2],*h] for row,h in zip(J,H)]
    nulls=[[F(1),F(1),F(1),F(0),F(0),F(0),F(0),F(0)]]
    for j in range(4):nulls.append([nuisance[0][j],nuisance[1][j],F(0),nuisance[2][j],*[F(i==j) for i in range(4)]])
    boxes=[]
    for p in profiles:
        R,limits=profile(p['name'],p['log_budget']);B=mm(nuisance,R)
        error_map=[[*v,*b] for v,b in zip(inverse,B)]
        nurow=[(1+nu)*(x-y) for x,y in zip(error_map[0],error_map[1])]
        targets=[*error_map,nurow]
        for epsilon in map(F,epsilons):
            if epsilon<=0:raise ValueError('positive reading budget required')
            budget=[epsilon]*3+limits;radii=[sum(abs(v)*w for v,w in zip(row,budget)) for row in targets]
            witnesses=[]
            for i,row in enumerate(targets):
                for sign in (-1,1):
                    inputs=[sign*w*(1 if v>=0 else -1) for v,w in zip(row,budget)]
                    witnesses.append(dict(target=i,sign=sign,input_exact=list(map(str,inputs)),
                                          target_error_exact=str(sum(v*w for v,w in zip(row,inputs)))))
            boxes.append(dict(profile=p['name'],log_frequency_budget_exact=str(epsilon),
                              geometry_log_budget_exact=str(F(p['log_budget'])),input_budgets_exact=list(map(str,budget)),
                              error_map_exact=[[str(v) for v in row] for row in error_map],nu_error_row_exact=list(map(str,nurow)),
                              target_radii_exact=list(map(str,radii)),attaining_witnesses=witnesses,
                              vertices_to_audit=2**len(budget)))
    return dict(material_group_order=['ln(E/rho)','ln(G/rho)','ln(kappa_s)'],
                geometry_order=list(DIMENSIONS),material_J_exact=[[str(v) for v in row] for row in J],
                geometry_J_exact=[[str(v) for v in row] for row in H],inverse_exact=[[str(v) for v in row] for row in inverse],
                full_parameter_order=['ln(E)','ln(G)','ln(rho)','ln(kappa_s)',*['ln('+v+')' for v in DIMENSIONS]],
                full_J_exact=[[str(v) for v in row] for row in full],full_null_vectors_exact=[[str(v) for v in row] for row in nulls],
                free_geometry_rank=3,free_geometry_nullity=5,error_boxes=boxes)
