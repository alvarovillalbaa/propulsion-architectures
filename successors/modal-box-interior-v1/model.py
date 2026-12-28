"""Correlated-box theorem and a certified corners-only counterexample."""
from fractions import Fraction as Q
import records
from numeric import I,ALPHA


def rule(bad,all_corners_physical,Rmin,Rmax,Tworst,star):
    if bad:return 'HAS_INCOMPATIBLE_CORNER','INHERITED_EXACT_CORNER_WITNESS'
    if not all_corners_physical:return 'UNRESOLVED_PARENT_CORNER','NO_CORNER_PREMISE'
    rc,tc=I(*star['ratio_interval']),I(*star['T_interval'])
    if Rmax.hi<rc.lo:return 'ALL_READOUTS_PHYSICAL_CERTIFIED','BELOW_CRITICAL_RATIO'
    if Rmin.lo>rc.hi:return 'ALL_READOUTS_PHYSICAL_CERTIFIED','ABOVE_CRITICAL_RATIO'
    if Tworst.hi<=tc.lo:return 'ALL_READOUTS_PHYSICAL_CERTIFIED','BELOW_GLOBAL_MASSLESS_MINIMUM'
    if Rmin.hi<rc.lo and Rmax.lo>rc.hi and Tworst.lo>tc.hi:return 'HAS_INCOMPATIBLE_CRITICAL_READING','ATTAINED_INTERIOR_FREQUENCY'
    return 'UNRESOLVED_CRITICAL_BOUNDARY','NUMERICAL_ENCLOSURES_OVERLAP'


def source_quantities(source):
    b1,b2=[I(*b) for b in source['source_beta_intervals']];k=Q(source['kappa'])
    return b2.square()/b1.square(),b1.square()*(1+1/k),b2.square()*(1+1/k)


def box(b,source,vertices,star):
    r=Q(b['factor']);R,S,T=source_quantities(source);Rmax=R*r*r;Tworst=T*r*r
    statuses={v['status'] for v in vertices};physical=statuses<={'PHYSICAL_UNIQUE','EXACT_SOURCE_SCALE_CONTROL'}
    status,proof=rule(b['incompatible_corner_ids'],physical,R,Rmax,Tworst,star)
    first_max=S*r*r;second_min=T/(r*r)
    if physical and (first_max.hi>=ALPHA.lo or second_min.lo<=ALPHA.hi):status,proof='UNRESOLVED_SPECTRAL_BOUNDARY','NUMERICAL_ENCLOSURES_OVERLAP'
    if b['status']=='ALL_READOUTS_PHYSICAL_CERTIFIED' and status!='ALL_READOUTS_PHYSICAL_CERTIFIED':
        if status.startswith('UNRESOLVED'):status,proof='ALL_READOUTS_PHYSICAL_CERTIFIED','INHERITED_FULL_BOX_CERTIFICATE'
        else:raise ValueError('contradiction with an accepted parent box certificate')
    factor=R*r/I(*star['ratio_interval'])
    if status=='HAS_INCOMPATIBLE_CRITICAL_READING':assert Q(factor.lo)>1/r and Q(factor.hi)<r
    return {'box_id':b['box_id'],'case_id':b['case_id'],'card_id':b['card_id'],'source_kappa':source['kappa'],'source_mu':source['mu'],
        'parent_status':b['status'],'parent_box_sha256':records.digest(b),'parent_vertices_sha256':records.digest(vertices),
        'factor':r,'source_ratio_interval':R.dump(),'ratio_at_q2_max_min_interval':R.dump(),'ratio_at_q2_max_max_interval':Rmax.dump(),
        'worst_T_interval':Tworst.dump(),'first_signature_max_interval':first_max.dump(),'second_signature_min_interval':second_min.dump(),
        'critical_first_frequency_squared_factor_interval':factor.dump(),'incompatible_corner_ids':b['incompatible_corner_ids'],
        'all_corners_physical':physical,'status':status,'proof':proof,'contains_physical_source_center':True,
        'empty_parameter_inverse_set_claimed':False,'complete_parameter_noise_inverse_enclosed':False}


def counterexample(parent,star,inp):
    endpoints=[]
    for k in inp['counterexample_endpoint_kappas']:
        s=next(s for s in parent['source_cases'] if s['kappa']==k and s['mu']==inp['counterexample_source_mu']);R,S,T=source_quantities(s)
        endpoints.append({'case_id':s['case_id'],'source_kappa':k,'source_mu':s['mu'],'source_case_sha256':records.digest(s),
            'ratio_interval':R.dump(),'massless_T_interval':T.dump(),'normalized_q1_interval':(I(1)/R).dump()})
    scale=2**inp['counterexample_dyadic_bits'];a=Q(star['T_interval'][1]);b=min(Q(e['massless_T_interval'][0]) for e in endpoints)
    ceiling=-((-a.numerator*scale)//a.denominator);floor=b.numerator*scale//b.denominator;Ttest=Q(ceiling+floor,2*scale)
    rc=I(*star['ratio_interval']);assert a<Ttest<b and Q(ALPHA.hi)<Ttest
    assert Q(endpoints[1]['ratio_interval'][1])<Q(rc.lo)<Q(rc.hi)<Q(endpoints[0]['ratio_interval'][0])
    pstar=I(1)/rc
    assert Q(endpoints[0]['normalized_q1_interval'][1])<Q(pstar.lo)<Q(pstar.hi)<Q(endpoints[1]['normalized_q1_interval'][0])
    assert Ttest*Q(endpoints[1]['normalized_q1_interval'][1])<Q(ALPHA.lo)
    status,proof=rule([],True,I(*endpoints[1]['ratio_interval']),I(*endpoints[0]['ratio_interval']),I(Ttest),star)
    assert status=='HAS_INCOMPATIBLE_CRITICAL_READING'
    return {'endpoints':endpoints,'normalized_q2':Q(1),'normalized_c':Ttest,'critical_normalized_q1_interval':pstar.dump(),
        'both_endpoint_readouts_physical':True,'critical_interior_readout_incompatible':True,'status':status,'proof':proof,
        'one_dimensional_authored_readout_box':True,'independent_physical_observation':False,'all_corner_condition_alone_is_sufficient':False}
