"""Crossing-frequency material sensitivities and exact local inverse error boxes."""
from decimal import Context,Decimal as D,ROUND_HALF_EVEN,localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path

p=Path(__file__).resolve().parent.parent/'blade-shear-v1/engine.py'
spec=importlib.util.spec_from_file_location('identify_frozen_shear_engine',p)
e=importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)


def context():return Context(prec=90,rounding=ROUND_HALF_EVEN)
def dec(q):
    q=F(q);return D(q.numerator)/D(q.denominator)


def fe_sensitivity(card,nu,kappa_s,source):
    with localcontext(context()):
        if source['nu']!=nu or source['harmonic'] not in (2,3) or len(source['roots'])!=1:
            raise ValueError('one admitted exposed2P/3P crossing required')
        n,h=source['elements'],source['harmonic'];root=source['roots'][0]
        eta,_,scale=e.r.spectral.physical(card,'3000');tau,sigma=e.parameters(card,nu,kappa_s)
        K,M,G,forms,free=e.fe_matrices(dec(eta),dec(tau),dec(sigma),n)
        H=[{j:h*h*M[i][j]-G[i][j] for j in row} for i,row in enumerate(K)]
        k0=D(root['kappa']);factor=e.factor(K,H,k0*(1-D('1e-18')))
        vector=[D(1)]*len(K)
        for _ in range(6):
            vector=e.solve_factor(factor,e.mv(H,vector));norm=e.dot(vector,e.mv(M,vector)).sqrt()
            vector=[v/norm for v in vector]
        elastic=e.dot(vector,e.mv(K,vector));denominator=e.dot(vector,e.mv(H,vector))
        kappa=elastic/denominator
        residual=max(abs(a-kappa*b) for a,b in zip(e.mv(K,vector),e.mv(H,vector)))/max(D(1),max(map(abs,e.mv(K,vector))))
        shear=dec(sigma)*e.dot(vector,e.mv(forms['shear'],vector))
        bending=e.dot(vector,e.mv(forms['bending'],vector))
        sensitivity=shear/(2*elastic)
        if residual>D('1e-40') or not 0<sensitivity<D('.5'):
            raise ArithmeticError('crossing sensitivity reconstruction failed:residual='+str(residual)+',s='+str(sensitivity))
        return {'nu':nu,'harmonic':h,'elements':n,'kappa':kappa,
                'rpm':60*(kappa*dec(scale)).sqrt()/(2*dec(e.r.spectral.PI)),
                'log_sigma_sensitivity':sensitivity,'log_sigma_sensitivity_exact':str(F(sensitivity)),
                'bending_form':bending,'weighted_shear_form':shear,'elastic_form':elastic,
                'weak_residual':residual,'vector':list(map(str,vector)),
                'group_log_scale_sensitivity':'1/2'}


def pair(s2,s3,nu,epsilons):
    """Exact algebra on the supplied serialized numerical sensitivities."""
    a,b=F(s2),F(s3);delta=b-a
    if delta==0:raise ArithmeticError('two crossing groups locally rank deficient')
    J=[[F(1,2),a],[F(1,2),b]]
    inverse=[[2*b/delta,-2*a/delta],[-1/delta,1/delta]]
    material=[[F(1,2)-s,s,F(-1,2),s] for s in (a,b)]
    budgets=[]
    for epsilon in map(F,epsilons):
        if epsilon<=0:raise ValueError('positive authored log-frequency budget required')
        radii=[epsilon*sum(map(abs,row)) for row in inverse]
        corners=[]
        for x,y in [(-1,-1),(-1,1),(1,-1),(1,1)]:
            error=[epsilon*x,epsilon*y]
            corners.append({'observed_log_RPM_error_exact':list(map(str,error)),
                            'group_log_error_exact':[str(sum(v*w for v,w in zip(row,error))) for row in inverse]})
        budgets.append({'log_RPM_error_bound_exact':str(epsilon),'group_log_error_radius_exact':list(map(str,radii)),
                        'conditional_nu_linear_error_radius_exact':str((1+F(nu))*radii[1]),'corners':corners})
    with localcontext(context()):
        trace=D('.5')+dec(a*a+b*b);det=dec(delta/2)
        largest=(trace+(trace*trace-4*det*det).sqrt())/2
        condition=largest/abs(det)
    return {'group_parameter_order':['ln(E/rho)','ln(kappa_s*G/E)'],
            'full_parameter_order':['ln(E)','ln(G)','ln(rho)','ln(kappa_s)'],
            'group_jacobian_exact':[[str(v) for v in row] for row in J],
            'full_jacobian_exact':[[str(v) for v in row] for row in material],
            'inverse_group_jacobian_exact':[[str(v) for v in row] for row in inverse],
            'structural_null_vectors_exact':[['1','1','1','0'],['0','1','0','-1']],
            'local_group_rank':2,'two_norm_condition_number':condition,'log_sensitivity_difference_exact':str(delta),
            'authored_error_boxes':budgets,
            'equal_log_RPM_budget_for_conditional_nu_error_0_01_exact':str(F('0.01')*abs(delta)/(2*(1+F(nu)))),
            'identification_scope':'Local groups only;nu conversion assumes isotropy and known fixed kappa_s.Geometric/model errors absent.'}
