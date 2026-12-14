"""Independent cone certificates and direct algebraic critical-point bounds."""
from collections import Counter
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path
import sys
import peak_records as record
import peak_inputs as source

def independent_process():
    forbidden={record.HERE/'peak_math.py',record.HERE/'study.py',source.PARENT/'model.py'}
    for module in list(sys.modules.values()):
        f=getattr(module,'__file__',None)
        if f and Path(f).resolve() in forbidden:raise AssertionError('audit imported producer')

def directed(x,y,shape):return abs(x-y) if shape=='LIPSCHITZ' else max(Q(0),y-x)
def value(pieces,x):
    p=next(p for p in pieces if Q(p[0])<=x<=Q(p[1]));return Q(p[2])*x+Q(p[3])

def check_envelope(pieces,points,shape,L,upper,counts):
    left=min(p['x'] for p in points);end=max(p['x'] for p in points);previous=None
    ids={p['id']:p for p in points}
    for piece in pieces:
        assert len(piece)==5;lo,hi,a,b=map(Q,piece[:4]);active=ids[piece[4]]
        assert lo==left and lo<hi<=end and abs(a)<=L and (shape=='LIPSCHITZ' or a<=0)
        if previous is not None:assert a*lo+b==previous
        for x in sorted({lo,hi,*[p['x'] for p in points if lo<p['x']<hi]}):
            y=a*x+b
            def cone(p):
                return p['upper']+L*directed(x,p['x'],shape) if upper else p['lower']-L*directed(p['x'],x,shape)
            assert y==cone(active)
            for p in points:
                bound=cone(p);assert y<=bound if upper else y>=bound;counts['source_cone_comparisons']+=1
        previous=a*hi+b;left=hi;counts['cone_segments']+=1
    assert left==end

def parts(pool,eps,maximum):
    t=pool['T_hi' if maximum else 'T_lo'];p=pool['P_lo' if maximum else 'P_hi'];shift=eps if maximum else -eps
    knots=sorted({Q(x) for piece in t+p for x in piece[:2]});out=[]
    for left,right in zip(knots,knots[1:]):
        x=(left+right)/2;tp=next(v for v in t if Q(v[0])<=x<=Q(v[1]));pp=next(v for v in p if Q(v[0])<=x<=Q(v[1]))
        a,b=Q(tp[2]),Q(tp[3])+shift;c,d=Q(pp[2]),Q(pp[3])-shift;cuts={left,right}
        for slope,intercept in [(a,b),(c,d)]:
            if slope:
                zero=-intercept/slope
                if left<zero<right:cuts.add(zero)
        ordered=sorted(cuts);out.extend((lo,hi,a,b,c,d) for lo,hi in zip(ordered,ordered[1:]))
    return out

def sqrt_interval(x):
    assert x>=0;n,d=isqrt(x.numerator),isqrt(x.denominator)
    if n*n==x.numerator and d*d==x.denominator:return Q(n,d),Q(n,d)
    scale=2**256;k=isqrt(x.numerator*scale*scale//x.denominator);return Q(k,scale),Q(k+1,scale)

def stationary(left,right,a,b,c,d):
    A,B,C=a*c,2*a*d,b*d
    if not A:return -C/B,-C/B
    lo,hi=sqrt_interval(B*B-4*A*C);den=2*A;roots=[]
    for sign in [-1,1]:
        vals=[(-B+sign*r)/den for r in [lo,hi]];u,v=min(vals),max(vals)
        if left<u<=v<right:roots.append((u,v))
    assert len(roots)==1;return roots[0]

def check_peak(peak,cells,pool,eps,maximum,counts):
    lower,upper=map(Q,[peak['lower'],peak['upper']]);assert 0<=lower<=upper
    critical=limits=positive=0;candidate_upper=Q(0)
    for left,right,a,b,c,d in cells:
        mid=(left+right)/2
        if a*mid+b<=0:continue
        positive+=1;assert c*mid+d>0
        for x in [left,right]:
            t,p=a*x+b,c*x+d
            if p>0:bound=x*max(Q(0),t)/p
            else:
                assert c and (not t or not x);bound=x*a/c if not t else b/c;limits+=1
            candidate_upper=max(candidate_upper,bound);counts['endpoint_or_limit_candidates']+=1
        def derivative(x):return a*c*x*x+2*a*d*x+b*d
        if a<0 and derivative(left)>0>derivative(right):
            lo,hi=stationary(left,right,a,b,c,d)
            if lo==hi:bound=lo*(a*lo+b)/(c*lo+d)
            else:bound=hi*max(a*lo+b,a*hi+b)/min(c*lo+d,c*hi+d)
            candidate_upper=max(candidate_upper,bound);critical+=1;counts['independent_quadratic_maxima']+=1
    assert candidate_upper<=upper
    witness=peak['witness']
    if witness is None:assert lower==upper==0 and not positive
    else:
        assert set(witness)=={'J','value','kind'};x=Q(witness['J']);t=value(pool['T_hi' if maximum else 'T_lo'],x)+(eps if maximum else -eps)
        p=value(pool['P_lo' if maximum else 'P_hi'],x)+(-eps if maximum else eps)
        assert p>0 and lower==Q(witness['value'])==x*max(Q(0),t)/p
        assert witness['kind'] in ['POINT','INTERIOR_MAXIMUM','ONE_SIDED_LIMIT'];counts['exact_lower_probes']+=1
    assert peak['interior_maxima']==critical and peak['one_sided_limits']==limits and peak['positive_cells']==positive
    assert upper-lower<=Q(1,10**14)*max(Q(1),upper);counts['peak_certificates']+=1

def verify(report,p,pin,counts):
    independent_process();cards,rows,points,parent=source.inputs(True)
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['source_rows']==rows
    assert report['limits']==p['limits'] and report['new_measurements']==0 and report['operating_authority']=='none'
    expected=list(source.families(cards,points));assert len(report['families'])==len(expected)==18
    parent_families={f['id']:f for f in parent['families']};statuses=Counter()
    for family,(fid,shape,channels) in zip(report['families'],expected,strict=True):
        assert family['id']==fid and family['shape']==shape
        assert family['observation_ids']=={k:[x['id'] for x in pts] for k,pts in channels.items()}
        assert len(family['caps'])==6
        label,_,cohort=fid.split(':')
        for caprow,text in zip(family['caps'],cards['slope_caps'],strict=True):
            L=Q(text);assert Q(caprow['L'])==L;pool=caprow['envelopes']
            assert set(pool)=={'T_lo','T_hi','P_lo','P_hi'}
            for key,channel,upper in [('T_lo','CT',False),('T_hi','CT',True),('P_lo','CP',False),('P_hi','CP',True)]:check_envelope(pool[key],channels[channel],shape,L,upper,counts)
            required=max([Q(0)]+[(i['lower']-j['upper']-L*directed(i['x'],j['x'],shape))/2 for pts in channels.values() for i in pts for j in pts])
            baseline=max(Q(next(s['epsilon'] for s in parent_families[':'.join([label,k,shape,cohort])]['samples'] if Q(s['L'])==L)) for k in ['CT','CP'])
            assert required==baseline;counts['parent_scalar_baselines']+=1
            assert len(caprow['queries'])==4
            for query,word in zip(caprow['queries'],cards['extra_absolute_coefficient_budgets'],strict=True):
                eps=Q(word);assert Q(query['epsilon'])==eps and Q(query['required_epsilon'])==required
                if eps<required:
                    assert query['status']=='INCOMPATIBLE';k,i,j=query['obstruction'];ids={x['id']:x for x in channels[k]};a,b=ids[i],ids[j]
                    assert (a['lower']-b['upper']-L*directed(a['x'],b['x'],shape))/2==required
                    assert set(query)=={'epsilon','status','required_epsilon','obstruction'};counts['incompatible_obstructions']+=1
                else:
                    for k,pts in channels.items():
                        for obs in pts:
                            lo=value(pool['T_lo' if k=='CT' else 'P_lo'],obs['x'])-eps
                            hi=value(pool['T_hi' if k=='CT' else 'P_hi'],obs['x'])+eps
                            assert obs['lower']-eps<=lo<=hi<=obs['upper']+eps;counts['whole_function_source_constraints']+=1
                    low=parts(pool,eps,False);high=parts(pool,eps,True)
                    poles=[x for l,r,a,b,c,d in high for x in [l,(l+r)/2,r] if x>0 and a*x+b>0 and c*x+d<=0]
                    check_peak(query['minimum_peak'],low,pool,eps,False,counts)
                    if poles:
                        assert query['status']=='UNBOUNDED_PEAK_SUPREMUM' and query['maximum_peak'] is None
                        w=query['unbounded_witness'];x=Q(w['J']);t=value(pool['T_hi'],x)+eps;power=value(pool['P_lo'],x)-eps
                        assert x>0 and t>0 and power<=0 and Q(w['thrust_upper'])==t and Q(w['power_lower'])==power
                        counts['unbounded_supremum_witnesses']+=1
                    else:
                        assert query['status']=='FINITE_PEAK_RANGE' and query['unbounded_witness'] is None
                        check_peak(query['maximum_peak'],high,pool,eps,True,counts)
                    assert set(query)=={'epsilon','status','required_epsilon','minimum_peak','maximum_peak','unbounded_witness'}
                statuses[query['status']]+=1;counts['queries']+=1
    expected_counts={'families':18,'source_rows':106,'observations':212,'caps':108,'queries':432,'statuses':dict(statuses),'cone_segments':counts['cone_segments']}
    assert report['counts']==expected_counts;independent_process();return expected_counts
