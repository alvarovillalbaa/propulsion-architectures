"""Decimal180 new-root audit; legacy premise verification is explicitly shared."""
import argparse
from collections import Counter
from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
import records
EPS=D('1e-110')


def dec(x):
    q=Q(x);return D(q.numerator)/D(q.denominator)


def atan_inverse(n,terms):
    x=D(1)/n;term=x;total=term
    for k in range(1,terms):term*=-x*x;total+=term/(2*k+1)
    return total


def pi():return 16*atan_inverse(5,150)-4*atan_inverse(239,60)


def trig(x,P,cosine=False):
    n=int((x/P).to_integral_value());x-=n*P;term=D(1) if cosine else x;total=term
    for k in range(1,120):
        a,b=(2*k-1,2*k) if cosine else (2*k,2*k+1);term*=-x*x/(a*b);total+=term
    return -total if n%2 else total


def enclose(pair,lo,hi=None,padding=None):
    a,b=map(Q,pair);hi=lo if hi is None else hi;assert a<=b
    if isinstance(lo,Q):
        assert a<=lo<=hi<=b
        if padding is not None:assert lo-a<Q(padding) and b-hi<Q(padding)
    else:assert dec(a)<=lo+EPS and hi-EPS<=dec(b)


def critical_check(r):
    P=pi();b0,b1=map(dec,r['beta2_interval']);k0,k1=map(dec,r['kappa_interval']);a0,a1=map(dec,r['beta1_interval'])
    def g(b):return b*trig(b,P)/trig(b,P,True)-((1+4*b*b).sqrt()-1)/2
    assert P<b0<b1<5*P/4 and g(b0)<-EPS and g(b1)>EPS and 1<k0<k1<10
    lo,hi=P,5*P/4
    for _ in range(300):
        mid=(lo+hi)/2
        if g(mid)<0:lo=mid
        else:hi=mid
        if hi-lo<D('1e-75'):break
    b=(lo+hi)/2;k=((1+4*b*b).sqrt()-1)/2
    assert a0*trig(a0,P)/trig(a0,P,True)<k0-EPS and a1*trig(a1,P)/trig(a1,P,True)>k1+EPS and 0<a0<a1<P/2
    lo,hi=D(0),P/2
    for _ in range(300):
        mid=(lo+hi)/2;f=mid*trig(mid,P)/trig(mid,P,True)-k
        if f<0:lo=mid
        else:hi=mid
        if hi-lo<D('1e-75'):break
    a=(lo+hi)/2;values={'kappa_interval':k,'lambda1_interval':a*a,'lambda2_interval':b*b,
        'S_interval':(1+1/k)*a*a,'T_interval':(1+1/k)*b*b,'ratio_interval':b*b/(a*a)}
    enclose(r['beta2_interval'],b);enclose(r['beta1_interval'],a)
    for field,value in values.items():enclose(r[field],value)
    assert Q(r['ratio_interval'][0])>9 and Q(r['stationarity_residual'][0])<=0<=Q(r['stationarity_residual'][1])
    assert abs(k*(k+1)-b*b)<D('1e-70') and r['definitions_are_correlated'] is True
    assert all(type(r[n]) is int and 0<=r[n]<=128 for n in ['critical_bisections','first_mode_bisections'])
    assert set(r)=={'beta2_interval','kappa_interval','beta1_interval','lambda1_interval','lambda2_interval','S_interval','T_interval','ratio_interval','stationarity_residual','critical_bisections','first_mode_bisections','definitions_are_correlated'}
    return P


def independent_rule(bad,physical,Rmin,Rmax,Tworst,star):
    if bad:return 'HAS_INCOMPATIBLE_CORNER','INHERITED_EXACT_CORNER_WITNESS'
    if not physical:return 'UNRESOLVED_PARENT_CORNER','NO_CORNER_PREMISE'
    a,b=map(Q,star['ratio_interval']);c,d=map(Q,star['T_interval'])
    if Q(Rmax[1])<a:return 'ALL_READOUTS_PHYSICAL_CERTIFIED','BELOW_CRITICAL_RATIO'
    if Q(Rmin[0])>b:return 'ALL_READOUTS_PHYSICAL_CERTIFIED','ABOVE_CRITICAL_RATIO'
    if Q(Tworst[1])<=c:return 'ALL_READOUTS_PHYSICAL_CERTIFIED','BELOW_GLOBAL_MASSLESS_MINIMUM'
    if Q(Rmin[1])<a and Q(Rmax[0])>b and Q(Tworst[0])>d:return 'HAS_INCOMPATIBLE_CRITICAL_READING','ATTAINED_INTERIOR_FREQUENCY'
    return 'UNRESOLVED_CRITICAL_BOUNDARY','NUMERICAL_ENCLOSURES_OVERLAP'


def source_intervals(s):
    a,b=map(Q,s['source_beta_intervals'][0]);c,d=map(Q,s['source_beta_intervals'][1]);k=Q(s['kappa'])
    return [c*c/(b*b),d*d/(a*a)],[a*a*(1+1/k),b*b*(1+1/k)],[c*c*(1+1/k),d*d*(1+1/k)]


def check_counterexample(r,parent,star,inp,P):
    assert len(r['endpoints'])==2;endpoints=[]
    for k,e in zip(inp['counterexample_endpoint_kappas'],r['endpoints'],strict=True):
        s=next(s for s in parent['source_cases'] if s['kappa']==k and s['mu']==inp['counterexample_source_mu']);R,S,T=source_intervals(s)
        enclose(e['ratio_interval'],*R,padding='1e-50');enclose(e['massless_T_interval'],*T,padding='1e-50');enclose(e['normalized_q1_interval'],1/R[1],1/R[0],padding='1e-50')
        assert {n:v for n,v in e.items() if n not in ['ratio_interval','massless_T_interval','normalized_q1_interval']}=={'case_id':s['case_id'],'source_kappa':k,'source_mu':s['mu'],'source_case_sha256':records.digest(s)};endpoints.append(e)
    scale=2**inp['counterexample_dyadic_bits'];a=Q(star['T_interval'][1]);b=min(Q(e['massless_T_interval'][0]) for e in endpoints)
    ceil=-((-a.numerator*scale)//a.denominator);floor=b.numerator*scale//b.denominator;T=Q(ceil+floor,2*scale)
    assert Q(r['normalized_c'])==T and a<T<b and dec(T)>P*P/4
    rc0,rc1=map(Q,star['ratio_interval']);assert Q(endpoints[1]['ratio_interval'][1])<rc0<rc1<Q(endpoints[0]['ratio_interval'][0])
    enclose(r['critical_normalized_q1_interval'],1/rc1,1/rc0,padding='1e-50');p0,p1=map(Q,r['critical_normalized_q1_interval'])
    assert Q(endpoints[0]['normalized_q1_interval'][1])<p0<=p1<Q(endpoints[1]['normalized_q1_interval'][0])
    assert dec(T*Q(endpoints[1]['normalized_q1_interval'][1]))<P*P/4
    expected={'endpoints':endpoints,'normalized_q2':'1','normalized_c':str(T),'critical_normalized_q1_interval':r['critical_normalized_q1_interval'],
        'both_endpoint_readouts_physical':True,'critical_interior_readout_incompatible':True,'status':'HAS_INCOMPATIBLE_CRITICAL_READING','proof':'ATTAINED_INTERIOR_FREQUENCY',
        'one_dimensional_authored_readout_box':True,'independent_physical_observation':False,'all_corner_condition_alone_is_sufficient':False}
    assert r==expected


def verify_inner(study,pin,parent,inp):
    star=study['critical'];P=critical_check(star);sources={s['case_id']:s for s in parent['source_cases']};rows=study['boxes'];assert len(rows)==70
    for b,r in zip(parent['boxes'],rows,strict=True):
        s=sources[b['case_id']];vertices=[v for v in parent['vertices'] if v['box_id']==b['box_id']];assert len(vertices)==8
        f=Q(b['factor']);R,S,T=source_intervals(s);fields={
            'source_ratio_interval':R,'ratio_at_q2_max_min_interval':R,'ratio_at_q2_max_max_interval':[R[0]*f*f,R[1]*f*f],
            'worst_T_interval':[T[0]*f*f,T[1]*f*f],'first_signature_max_interval':[S[0]*f*f,S[1]*f*f],
            'second_signature_min_interval':[T[0]/(f*f),T[1]/(f*f)],
            'critical_first_frequency_squared_factor_interval':[R[0]*f/Q(star['ratio_interval'][1]),R[1]*f/Q(star['ratio_interval'][0])]}
        for field,value in fields.items():enclose(r[field],*value,padding='1e-50')
        physical={v['status'] for v in vertices}<={'PHYSICAL_UNIQUE','EXACT_SOURCE_SCALE_CONTROL'}
        status,proof=independent_rule(b['incompatible_corner_ids'],physical,r['ratio_at_q2_max_min_interval'],r['ratio_at_q2_max_max_interval'],r['worst_T_interval'],star)
        if physical and (dec(r['first_signature_max_interval'][1])>=P*P/4 or dec(r['second_signature_min_interval'][0])<=P*P/4):status,proof='UNRESOLVED_SPECTRAL_BOUNDARY','NUMERICAL_ENCLOSURES_OVERLAP'
        if b['status']=='ALL_READOUTS_PHYSICAL_CERTIFIED' and status!='ALL_READOUTS_PHYSICAL_CERTIFIED':
            assert status.startswith('UNRESOLVED');status,proof='ALL_READOUTS_PHYSICAL_CERTIFIED','INHERITED_FULL_BOX_CERTIFICATE'
        if status=='HAS_INCOMPATIBLE_CRITICAL_READING':assert Q(r['critical_first_frequency_squared_factor_interval'][0])>1/f and Q(r['critical_first_frequency_squared_factor_interval'][1])<f
        expected={'box_id':b['box_id'],'case_id':b['case_id'],'card_id':b['card_id'],'source_kappa':s['kappa'],'source_mu':s['mu'],
            'parent_status':b['status'],'parent_box_sha256':records.digest(b),'parent_vertices_sha256':records.digest(vertices),'factor':str(f),
            **{n:r[n] for n in fields},'incompatible_corner_ids':b['incompatible_corner_ids'],'all_corners_physical':physical,'status':status,'proof':proof,
            'contains_physical_source_center':True,'empty_parameter_inverse_set_claimed':False,'complete_parameter_noise_inverse_enclosed':False}
        assert r==expected
    check_counterexample(study['corners_only_counterexample'],parent,star,inp,P)
    counts={'source_cases':35,'parent_boxes':70,'parent_vertices_rechecked':560,'parent_box_statuses':parent['counts']['box_statuses'],
        'box_statuses':dict(Counter(r['status'] for r in rows)),'proof_routes':dict(Counter(r['proof'] for r in rows)),
        'prior_open_interiors_resolved':sum(r['parent_status']=='INTERIOR_NOT_CERTIFIED' and not r['status'].startswith('UNRESOLVED') for r in rows),
        'inherited_incompatible_corner_ids':sum(len(r['incompatible_corner_ids']) for r in rows),'authored_counterexamples':1}
    expected={'version':records.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':records.sha(records.HERE/'source-binding.json'),
        'parent_study_sha256':inp['parent_study_sha256'],'parent_audit_sha256':inp['parent_audit_sha256'],'counts':counts,'inherited_vertex_statuses':parent['counts']['vertex_statuses'],
        'parent_independent_auditor_reused_by_both':True,'parent_qualification_rechecked_not_newly_independent':True,'all_source_boxes_contain_physical_centers':True,
        'new_measurements':0,'new_untouched_holdout':False,'material_parameters_identified':False,'physical_validation':False,'complete_parameter_noise_inverse_enclosed':False,
        'physical_error_coverage_verified':False,'rotor_qualification':False,'operating_authority':'none'}
    assert {k:v for k,v in study.items() if k not in ['critical','boxes','corners_only_counterexample']}==expected
    return {'version':records.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':records.sha(records.HERE/'results/study.json'),'counts':counts,
        'legacy_parent_auditor_shared':True,'legacy_corner_decisions_rechecked':560,'independently_refined_new_roots':2,'new_critical_endpoint_signs_checked':4,
        'source_derived_interval_enclosures_checked':490,'correlated_box_decisions_checked':70,'authored_counterexample_checked':True,
        'new_primary_model_numeric_or_old_interval_kernel_imported':False,'shared_written_proof_and_legacy_verification':True,
        'formal_proof_assistant':False,'physical_validation':False,'complete_parameter_noise_inverse_enclosed':False}


def verify(study,pin):
    records.checked(pin);inp=records.load(records.HERE/'inputs.json');parent=records.parent()
    with localcontext() as ctx:
        ctx.prec=180;return verify_inner(study,pin,parent,inp)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    assert records.sha(records.HERE/'results/study.json')==a.study_sha256;obj=verify(records.load(records.HERE/'results/study.json'),a.freeze_sha256);path=records.HERE/'results/audit.json'
    if a.mode=='capture':records.write(path,obj)
    elif records.sha(path)!=a.audit_sha256 or path.read_bytes()!=records.encoded(obj):raise ValueError('exact audit replay')
    print({'status':'PASS','mode':a.mode,'sha256':records.sha(path),'counts':obj['counts']})
