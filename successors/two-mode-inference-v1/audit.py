"""Independent implicit-root derivatives,Gauss-Jordan and rational identities."""
import argparse
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import record

def dec(q):
    q=F(q);return Decimal(q.numerator)/Decimal(q.denominator)


def trig(x,cosine=False):
    term=Decimal(1) if cosine else x;total=term
    for n in range(1,160):
        term*=-x*x/Decimal((2*n-1)*(2*n) if cosine else (2*n)*(2*n+1));total+=term
    return total


@lru_cache(maxsize=70)
def refine(k,mu,lo,hi):
    k,mu=dec(k),dec(mu);lo,hi=dec(lo),dec(hi)
    def residual(x):return x*trig(x)/trig(x,True)+mu*x*x-k
    assert residual(lo)<0<residual(hi)
    for _ in range(180):
        mid=(lo+hi)/2
        if residual(mid)<0:lo=mid
        else:hi=mid
    return (lo+hi)/2


def contains(pair,value):
    lo,hi=map(dec,pair)
    if lo==hi:assert abs(value-lo)<=Decimal('1e-100')*max(Decimal(1),abs(value))
    else:assert lo<=value<=hi,(pair,str(value))


def inverse(a):
    n=len(a);rows=[list(r)+[Decimal(i==j) for j in range(n)] for i,r in enumerate(a)];det=Decimal(1)
    for j in range(n):
        pivot=max(range(j,n),key=lambda i:abs(rows[i][j]))
        if pivot!=j:rows[pivot],rows[j]=rows[j],rows[pivot];det=-det
        scale=rows[j][j];assert scale!=0;det*=scale;rows[j]=[v/scale for v in rows[j]]
        for i in range(n):
            if i==j:continue
            factor=rows[i][j];rows[i]=[x-factor*y for x,y in zip(rows[i],rows[j],strict=True)]
    return [r[n:] for r in rows],det


def det3(a):
    return a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])+a[0][1]*(a[1][2]*a[2][0]-a[1][0]*a[2][2])+a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0])


def rational_checks(k,mu,betas):
    k,mu=F(k),F(mu);l1,l2=[((F(lo)+F(hi))/2)**2 for lo,hi in betas];B0=k*(k+1)
    B1=k+(1+mu)*l1+(k-mu*l1)**2;B2=k+(1+mu)*l2+(k-mu*l2)**2
    J=[[-k/(k+1),-1/(k+1),F(0)],[F(1,2)-k/B1,k/B1,-l1/B1],[F(1,2)-k/B2,k/B2,-l2/B2]]
    H=(l2-l1)*(B0+mu*mu*l1*l2)/2
    assert det3(J)==H/((k+1)*B1*B2)>0
    # Eliminate the static row,then independently solve the remaining 2x2 system.
    A1=B1/2-B0;A2=B2/2-B0;assert l1*A2-l2*A1==H
    for col in range(3):
        c,u,v=[F(j==col) for j in range(3)];r1=B1*u+B0*c;r2=B2*v+B0*c
        d=(-l2*r1+l1*r2)/H;m=(A1*r2-A2*r1)/H;K=-k*d-(k+1)*c
        for row in range(3):assert sum(x*y for x,y in zip(J[row],[d,K,m],strict=True))==F(row==col)
    return 11


def verify(study,pin):
    p=record.checked(pin);inp=record.load(record.HERE/'inputs.json');parent=record.load(record.OWNER/'successors/root-inertia-v1/results/study.json')
    assert [(r['kappa_exact'],r['mu_exact']) for r in parent['rows']]==[(k,m) for k in inp['support_ratios'] for m in inp['root_inertia_ratios']]
    assert len(study['cases'])==35;statuses=[];mu_statuses=[];vertices=0;polynomial=0;scalar=0
    with localcontext() as ctx:
        ctx.prec=120
        for i,(case,source) in enumerate(zip(study['cases'],parent['rows'],strict=True)):
            assert case['case_id']==f'parent-row:{i}' and case['parent_row']==i and case['kappa']==source['kappa_exact'] and case['mu']==source['mu_exact']
            core=case['core'];betas=[r['beta_exact'] for r in source['modes'][:2]];assert core['beta_source_intervals']==betas
            k,mu=dec(case['kappa']),dec(case['mu']);beta=[refine(case['kappa'],case['mu'],*b) for b in betas];lam=[b*b for b in beta]
            D=[trig(b)/trig(b,True)+b/(trig(b,True)**2)+2*mu*b for b in beta]
            B=[b*d for b,d in zip(beta,D,strict=True)]
            J=[[-k/(k+1),-1/(k+1),Decimal(0)]]+[[Decimal('.5')-k/(b*d),k/(b*d),-b/d] for b,d in zip(beta,D,strict=True)]
            inv,det=inverse(J);assert det>0;contains(core['determinant'],det);scalar+=1
            for name,actual in [('jacobian',J),('inverse_jacobian',inv)]:
                for row,values in zip(core[name],actual,strict=True):
                    for bounds,value in zip(row,values,strict=True):contains(bounds,value);scalar+=1
            for bounds,value in zip(core['lambda'],lam,strict=True):contains(bounds,value);scalar+=1
            for bounds,value in zip(core['B'],B,strict=True):contains(bounds,value);scalar+=1
            B0=k*(k+1);muprime=(2*B0-B[0])/(2*B0*lam[0]);gprime=1/B[1]-1/(2*B0)-lam[1]*muprime/B[1]
            assert muprime>0 and gprime<0;contains(core['mu_prime_fixed_pair'],muprime);contains(core['second_log_frequency_prime_fixed_pair'],gprime);scalar+=2
            assert core['full_local_rank_certified'] and core['conditional_global_uniqueness_by_written_proof'] and core['nonlinear_inverse_existence_or_noise_set_computed'] is False
            assert F(core['identity_max_interval_width'])<=F(p['identity_interval_width_max'])
            for name,matrix,v,target in [('scale_forward',J,[2,2,0],[-2,1,1]),('scale_inverse',inv,[-2,1,1],[2,2,0])]:
                for bounds,row,q in zip(core[name],matrix,target,strict=True):
                    value=sum(x*y for x,y in zip(row,v,strict=True));contains(bounds,value);assert abs(value-q)<Decimal('1e-90');scalar+=1
            polynomial+=rational_checks(case['kappa'],case['mu'],betas)
            assert len(case['noise_boxes'])==2
            for box,card in zip(case['noise_boxes'],inp['independent_log_readout_radius_cards'],strict=True):
                assert box['card_id']==card['id'] and box['radii']==card['radii'] and not box['negative_mu_steps_clipped'] and not box['nonlinear_error_or_physical_coverage_claimed']
                eps=list(map(dec,card['radii']));radii=[sum(abs(a)*e for a,e in zip(row,eps,strict=True)) for row in inv]
                for bounds,value in zip(box['parameter_radius_bounds'],radii,strict=True):contains(bounds,value);scalar+=1
                r=max(radii[0],radii[1],radii[2]/(1+mu));contains(box['maximum_scaled_step_radius'],r);scalar+=1
                lo,hi=map(F,box['maximum_scaled_step_radius']);gate=F(p['parameter_step_diagnostic_radius'])
                assert box['step_size_diagnostic']==('WITHIN_AUTHORED_RADIUS' if hi<=gate else 'OUTSIDE_AUTHORED_RADIUS' if lo>gate else 'UNRESOLVED');statuses.append(box['step_size_diagnostic'])
                assert len(box['vertices'])==8
                for v,signs in zip(box['vertices'],product([-1,1],repeat=3),strict=True):
                    errors=[F(e)*s for e,s in zip(card['radii'],signs,strict=True)]
                    assert v['signs']==list(signs) and v['readout_delta']==list(map(str,errors))
                    values=[sum(a*dec(e) for a,e in zip(row,errors,strict=True)) for row in inv]
                    for bounds,value in zip(v['parameter_delta'],values,strict=True):contains(bounds,value);scalar+=1
                    lo,hi=map(F,v['parameter_delta'][2]);lo+=F(case['mu']);hi+=F(case['mu'])
                    assert v['root_inertia_step_status']==('NEGATIVE_MU' if hi<0 else 'NONNEGATIVE_MU' if lo>=0 else 'UNRESOLVED');mu_statuses.append(v['root_inertia_step_status']);vertices+=1
    counts={'cases':35,'source_modal_brackets_consumed':70,'full_local_rank_certificates':35,'noise_boxes':70,'linear_vertices':vertices,
        'step_size_diagnostics':dict(Counter(statuses)),'root_inertia_step_statuses':dict(Counter(mu_statuses)),'zero_root_inertia_source_cases':7}
    assert study['counts']==counts and vertices==560
    assert study['version']==record.VERSION and study['status']=='PASS' and study['freeze_sha256']==pin and study['source_binding_sha256']==record.sha(record.HERE/'source-binding.json')
    assert study['parent_study_sha256']==inp['parent_study_sha256'] and study['parent_audit_sha256']==inp['parent_audit_sha256']
    assert study['readouts_are_previously_exposed_model_outputs'] and study['conditional_exact_model_uniqueness_by_written_proof']
    assert all(study[k] is False for k in ['material_parameters_identified','physical_validation','nonlinear_noise_inverse_enclosed','rotor_qualification']) and study['new_measurements']==0 and study['operating_authority']=='none'
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':record.sha(record.HERE/'results/study.json'),'counts':counts,
        'independently_refined_parent_roots':70,'independent_Decimal120_scalar_checks':scalar,'exact_rational_polynomial_checks':polynomial,
        'primary_model_interval_or_study_imported':False,'shared_parent_brackets_written_model_and_IO':True,'formal_proof_assistant':False,'independent_physical_validation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    assert record.sha(record.HERE/'results/study.json')==a.study_sha256;obj=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj):raise ValueError('exact audit replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
