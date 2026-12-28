"""Independent Decimal160 endpoint certificates; no primary numerical imports."""
import argparse
from collections import Counter
from decimal import Decimal as D,getcontext
from fractions import Fraction as Q
from itertools import product
import record
getcontext().prec=160
EPS=D('1e-110')


def decimal(x):
    q=Q(x);return D(q.numerator)/D(q.denominator)


def atan_inverse(n,terms):
    x=D(1)/n;term=x;total=term
    for k in range(1,terms):term*=-x*x;total+=term/(2*k+1)
    return total


PI=16*atan_inverse(5,120)-4*atan_inverse(239,45);ALPHA=PI*PI/4


def trig(x,cosine=False):
    n=int((x/PI).to_integral_value());x-=n*PI;term=D(1) if cosine else x;total=term
    for k in range(1,100):
        a,b=(2*k-1,2*k) if cosine else (2*k,2*k+1);term*=-x*x/(a*b);total+=term
    return -total if n%2 else total


def sigma(b):return D(1) if b==0 else b*b+b*trig(b,True)/trig(b)
def stiffness(b):return D(0) if b==0 else b*trig(b)/trig(b,True)


def enclosure(pair,lo,hi,padding=None):
    a,b=map(Q,pair);assert a<=b
    if isinstance(lo,Q):
        assert a<=lo<=hi<=b
        if padding is not None:assert lo-a<Q(padding) and b-hi<Q(padding)
    else:assert decimal(a)<=lo+EPS and hi-EPS<=decimal(b)


def check_boundary(key,r):
    assert key==record.digest(r['S_interval']);s0,s1=map(decimal,r['S_interval']);b0,b1=map(decimal,r['massless_first_beta_interval']);k0,k1=map(decimal,r['massless_kappa_interval']);c0,c1=map(decimal,r['massless_second_beta_interval'])
    assert s1>1 and s1<ALPHA and 0<=b0<b1<PI/2 and 0<=k0<k1
    crossing=s0<=1;assert r['crosses_S_one']==crossing and type(r['bisections']) is int and 0<=r['bisections']<=256
    assert sigma(b1)>s1+EPS
    if crossing:
        assert b0==k0==0 and c0<PI<c1<3*PI/2 and stiffness(c1)>k1+EPS
        assert decimal(r['massless_T_interval'][0])<=(1+1/k1)*ALPHA*4+EPS and r['massless_T_interval'][1] is None
    else:
        assert s0>1 and sigma(b0)<s0-EPS and k0>0 and PI<c0<c1<3*PI/2
        assert stiffness(c0)<k0-EPS and stiffness(c1)>k1+EPS
        enclosure(r['massless_T_interval'],(1+1/k1)*c0*c0,(1+1/k0)*c1*c1)
    enclosure(r['massless_kappa_interval'],stiffness(b0),stiffness(b1))
    assert set(r)=={'S_interval','crosses_S_one','massless_first_beta_interval','massless_kappa_interval','massless_second_beta_interval','massless_T_interval','bisections'}
    return 1 if crossing else 2


def decide(r,boundaries,used):
    assert set(r)=={'S_interval','T_interval','boundary_id','status'}
    s0,s1=map(decimal,r['S_interval']);t0,t1=map(decimal,r['T_interval']);assert s0<=s1 and t0<=t1
    if s1<=0 or t1<=0:status='NO_POSITIVE_READOUT'
    elif s0>=ALPHA:status='NO_FIRST_SIGNATURE'
    elif t1<=ALPHA:status='NO_SECOND_SIGNATURE'
    elif s0<=0 or s1>=ALPHA or t0<=ALPHA:status='UNRESOLVED_NUMERICAL_BOUNDARY'
    elif s1<=1:status='PHYSICAL_UNIQUE'
    else:
        key=record.digest(r['S_interval']);assert r['boundary_id']==key and key in boundaries;used.add(key);b=boundaries[key]
        assert b['S_interval']==r['S_interval'];lo,hi=b['massless_T_interval']
        status='PHYSICAL_UNIQUE' if t1<=decimal(lo) else 'NO_NONNEGATIVE_ROOT_INERTIA' if hi is not None and t0>decimal(hi) else 'UNRESOLVED_NUMERICAL_BOUNDARY'
        assert r['status']==status;return status
    assert r['boundary_id'] is None and r['status']==status;return status


def exact_signatures(source):
    k=Q(source['kappa']);out=[]
    for mode,bounds in enumerate(source['source_beta_intervals']):
        lo,hi=map(Q,bounds);a,b=decimal(lo),decimal(hi);assert (0<a<b<PI/2) if mode==0 else (PI/2<a<b<3*PI/2)
        for z,wanted in [(a,-1),(b,1)]:
            residual=z*trig(z)+(decimal(source['mu'])*z*z-decimal(k))*trig(z,True)
            if mode:residual=-residual
            assert wanted*residual>EPS
        out.append((lo*lo*(1+1/k),hi*hi*(1+1/k)))
    return out


def verify(study,pin):
    record.checked(pin);inp=record.load(record.HERE/'inputs.json');sources=record.source(inp);cases=study['source_cases'];vertices=study['vertices'];boxes=study['boxes'];boundaries=study['boundaries'];used=set()
    assert len(cases)==35 and len(vertices)==560 and len(boxes)==70
    boundary_endpoints=sum(check_boundary(k,r) for k,r in boundaries.items());expected_boxes=[];cursor=0;case_keys=set(sources[0])|{'S0_interval','T0_interval'}
    for source,c in zip(sources,cases,strict=True):
        assert set(c)==case_keys and {k:c[k] for k in source}==source
        S,T=exact_signatures(source);enclosure(c['S0_interval'],*S,padding='1e-50');enclosure(c['T0_interval'],*T,padding='1e-50')
        for card in inp['finite_readout_cards']:
            r=Q(card['factor']);name=source['case_id']+':'+card['id'];chosen=[]
            for signs in product(inp['vertex_sign_order'],repeat=3):
                v=vertices[cursor];cursor+=1;cf,f1,f2=[r**s for s in signs];scale=cf*f1==cf*f2==1
                enclosure(v['S_interval'],S[0]*cf*f1,S[1]*cf*f1,padding='1e-50');enclosure(v['T_interval'],T[0]*cf*f2,T[1]*cf*f2,padding='1e-50')
                core={k:v[k] for k in ['S_interval','T_interval','boundary_id','status']}
                if scale:assert v['status']=='EXACT_SOURCE_SCALE_CONTROL' and v['boundary_id'] is None
                else:decide(core,boundaries,used)
                extra={'vertex_id':name+':'+','.join(map(str,signs)),'box_id':name,'case_id':source['case_id'],'card_id':card['id'],'signs':list(signs),
                    'readout_factors':[cf,f1,f2],'exact_scale_parameters':None if not scale else {'kappa':Q(source['kappa']),'mu':Q(source['mu']),'rigidity_over_source':1/cf,'root_stiffness_over_source':1/cf}}
                assert {k:v0 for k,v0 in v.items() if k not in core}==record.pack(extra);chosen.append(v)
            b=boxes[len(expected_boxes)];bad=[v['vertex_id'] for v in chosen if v['status'].startswith('NO_')];unknown=[v['vertex_id'] for v in chosen if v['status'].startswith('UNRESOLVED')];outer=b['outer_rectangle_decision']
            if bad:status='HAS_INCOMPATIBLE_CORNER';assert outer is None
            elif unknown:status='NUMERICAL_UNRESOLVED_CORNER';assert outer is None
            else:
                enclosure(outer['S_interval'],Q(c['S0_interval'][0])/r**2,Q(c['S0_interval'][1])*r**2,padding='1e-50')
                enclosure(outer['T_interval'],Q(c['T0_interval'][0])/r**2,Q(c['T0_interval'][1])*r**2,padding='1e-50')
                result=decide(outer,boundaries,used);status='ALL_READOUTS_PHYSICAL_CERTIFIED' if result=='PHYSICAL_UNIQUE' else 'INTERIOR_NOT_CERTIFIED'
            expected_boxes.append({'box_id':name,'case_id':source['case_id'],'card_id':card['id'],'factor':r,'vertex_statuses':dict(Counter(v['status'] for v in chosen)),
                'incompatible_corner_ids':bad,'unresolved_corner_ids':unknown,'outer_rectangle_decision':outer,'status':status,
                'contains_physical_source_center':True,'empty_parameter_set_claimed':False,'complete_parameter_noise_inverse_enclosed':False})
    assert boxes==record.pack(expected_boxes)
    controls=study['domain_controls'];assert len(controls)==12
    for c,r in zip(inp['domain_controls'],controls,strict=True):
        enclosure(r['S_interval'],Q(c['S']),Q(c['S']),padding='1e-50');enclosure(r['T_interval'],Q(c['T']),Q(c['T']),padding='1e-50')
        core={k:r[k] for k in ['S_interval','T_interval','boundary_id','status']};assert decide(core,boundaries,used)==c['expected']
        assert {k:v for k,v in r.items() if k not in core}=={'control_id':c['id'],'expected':c['expected']}
    assert used==set(boundaries),'no omitted or unrelated boundary certificate'
    enclosure(study['alpha_interval'],ALPHA,ALPHA)
    counts={'source_cases':35,'source_modal_brackets':70,'finite_boxes':70,'finite_vertices':560,'vertex_statuses':dict(Counter(v['status'] for v in vertices)),
        'box_statuses':dict(Counter(b['status'] for b in boxes)),'exact_scale_vertices':sum(v['status']=='EXACT_SOURCE_SCALE_CONTROL' for v in vertices),
        'nonlinear_boundary_certificates':len(boundaries),'domain_controls':12};assert counts['exact_scale_vertices']==140
    expected={'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),'counts':counts,
        'parent_study_sha256':inp['parent_study_sha256'],'two_mode_study_sha256':inp['two_mode_study_sha256'],
        'readouts_are_exposed_model_predictions':True,'new_finite_boxes_equal_old_differential_boxes':False,'every_box_contains_a_physical_source_center':True,
        'new_measurements':0,'new_untouched_holdout':False,'material_parameters_identified':False,'physical_validation':False,
        'complete_parameter_noise_inverse_enclosed':False,'physical_error_coverage_verified':False,'rotor_qualification':False,'operating_authority':'none'}
    omitted={'source_cases','vertices','boxes','boundaries','domain_controls','alpha_interval'};assert {k:v for k,v in study.items() if k not in omitted}==record.pack(expected)
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':record.sha(record.HERE/'results/study.json'),'counts':counts,
        'independent_parent_modal_endpoint_checks':140,'boundary_signature_endpoint_checks':boundary_endpoints,'boundary_second_mode_endpoint_checks':boundary_endpoints,
        'finite_vertex_decisions_checked':560,'exact_source_scale_controls':140,'continuous_box_diagnostics_checked':70,'domain_controls_checked':12,
        'primary_image_numeric_or_old_interval_module_imported':False,'shared_source_IO_written_global_image_and_uniqueness_proofs':True,
        'formal_proof_assistant':False,'physical_validation':False,'complete_parameter_noise_inverse_enclosed':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    assert record.sha(record.HERE/'results/study.json')==a.study_sha256;obj=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj):raise ValueError('exact audit replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
