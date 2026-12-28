"""Separate Bernstein subdivision checks of complete cubic support and duals."""
from collections import Counter
from fractions import Fraction as Q
from math import comb
import momentum_records as record

PAIRS=[('T_lo','P_hi'),('T_hi','P_hi'),('T_lo','P_lo'),('T_hi','P_lo')]

def k_bounds():
    def atan(n,terms):
        s=Q(0)
        for k in range(terms):s+=Q((-1)**k,(2*k+1)*n**(2*k+1))
        other=s+Q((-1)**terms,(2*terms+1)*n**(2*terms+1))
        return sorted((s,other))
    a,b=atan(5,60),atan(239,20);pi=[16*a[0]-4*b[1],16*a[1]-4*b[0]];s=2**128
    low=2/pi[1]*s;high=2/pi[0]*s
    return Q(low.numerator//low.denominator,s),Q(-((-high.numerator)//high.denominator),s)

K=k_bounds()

def segment(pieces,x,offset):
    matches=[z for z in pieces if Q(z[0])<x<Q(z[1])]
    assert len(matches)==1
    return Q(matches[0][2]),Q(matches[0][3])+offset

def domains(pool,e,tn,pn):
    breaks=sorted(set(Q(s[i]) for n in [tn,pn,'P_hi'] for s in pool[n] for i in [0,1]));parts=[]
    for l,r in zip(breaks,breaks[1:]):
        x=(l+r)/2;t=segment(pool[tn],x,e if tn=='T_hi' else -e);p=segment(pool[pn],x,e if pn=='P_hi' else -e);u=segment(pool['P_hi'],x,e)
        z=-t[1]/t[0] if t[0] else l
        vertices=sorted({l,r}|({z} if l<z<r else set()))
        for a,b in zip(vertices,vertices[1:]):parts.append((a,b,t if t[0]*(a+b)/2+t[1]>0 else (Q(0),Q(0)),p,u))
    return parts

def coefficients(t,p,k,delta):
    a,b=t;c,d=p;d+=delta
    return [d*d-k*b**3,2*c*d-b*d-k*3*a*b*b,c*c-a*d-b*c-k*3*a*a*b,-a*c-k*a**3]

def eval_poly(c,x):return sum(v*x**i for i,v in enumerate(c))

def bernstein(c,l,h):
    power=[sum(c[i]*comb(i,j)*l**(i-j)*(h-l)**j for i in range(j,4)) for j in range(4)]
    return [sum(power[k]*Q(comb(j,k),comb(3,k)) for k in range(j+1)) for j in range(4)]

def certify(c,l,h,counts,depth=0):
    beta=bernstein(c,l,h);counts['Bernstein_nodes']+=1
    if min(beta)>=0:return
    if max(beta)<0 or eval_poly(c,l)<0 or eval_poly(c,h)<0:raise ValueError('negative cubic')
    if depth>=96:raise ValueError('unresolved Bernstein certificate')
    m=(l+h)/2;certify(c,l,m,counts,depth+1);certify(c,m,h,counts,depth+1)

def verify_job(job,parts,tolerance,counts):
    lo,hi,slack=map(Q,(job['delta_lower'],job['delta_upper'],job['source_upper_slack']))
    assert 0<=lo<=hi and hi-lo<=tolerance
    actual=min((u[0]-p[0])*x+u[1]-p[1] for a,b,t,p,u in parts for x in [a,b]);assert actual==slack>=0
    assert job['upper_certificate']=={'support':list(map(str,[parts[0][0],parts[-1][1]])),'complete_cells':len(parts),'P_nonnegative_and_cubic_nonnegative':True}
    for l,h,t,p,u in parts:
        assert min(p[0]*x+p[1]+hi for x in [l,h])>=0
        certify(coefficients(t,p,K[1],hi),l,h,counts);counts['whole_support_cells']+=1
    if hi==0:
        assert lo==0 and job['base_gate']=='PASS' and job['lower_witness'] is None and job['bisections']==0
    else:
        assert job['base_gate']=='VIOLATION' and job['bisections']>0
        w=job['lower_witness'];idx=w['cell'];assert isinstance(idx,int) and 0<=idx<len(parts)
        l,h,t,p,u=parts[idx];x=Q(w['J']);assert l<=x<=h
        if w['reason']=='NEGATIVE_POWER':assert p[0]*x+p[1]+lo<0
        else:
            assert w['reason']=='IDEAL_POWER_DEFICIT' and eval_poly(coefficients(t,p,K[0],lo),x)<0
        counts['strict_lower_duals']+=1
    expected='ADMITTED_CONSTANT_REPAIR' if hi<=slack else 'NO_CONSTANT_REPAIR_WITHIN_SOURCE_BOUNDS' if lo>slack else 'NUMERICAL_BOUNDARY_UNRESOLVED'
    assert job['repair']==expected
    counts['jobs']+=1

def verify(report,p,pin,counts):
    parent=record.load(record.PARENT/'results/study.json')
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['limits']==p['limits']
    assert report['new_measurements']==0 and report['operating_authority']=='none'
    expected=[(f,c,q) for f in parent['families'] for c in f['caps'] for q in c['queries']]
    assert len(report['queries'])==len(expected)==432
    for got,(f,c,q) in zip(report['queries'],expected,strict=True):
        assert [got[k] for k in ['family','shape','L','epsilon','parent_status']]==[f['id'],f['shape'],c['L'],q['epsilon'],q['status']]
        counts['queries']+=1
        if q['status']=='INCOMPATIBLE':
            assert got['status']=='INCOMPATIBLE' and got['jobs']==[] and got['quantifiers'] is None;counts['incompatible']+=1;continue
        assert got['status']=='COMPATIBLE' and len(got['jobs'])==4
        for job,(tn,pn) in zip(got['jobs'],PAIRS,strict=True):
            assert job['T']==tn and job['P']==pn
            verify_job(job,domains(c['envelopes'],Q(q['epsilon']),tn,pn),Q(p['shift_tolerance']),counts)
        gates=[j['base_gate']=='PASS' for j in got['jobs']]
        assert got['quantifiers']=={'exists_T_exists_P':gates[0],'forall_T_exists_P':gates[1],'forall_T_forall_P':gates[3]}
        if gates[3]:assert all(gates)
        if not gates[0]:assert not any(gates)
    summary={'queries':432,'incompatible':317,'compatible':115,'corner_jobs':460,
        'base_gates':dict(Counter(j['base_gate'] for q in report['queries'] for j in q['jobs'])),
        'repairs':dict(Counter(j['repair'] for q in report['queries'] for j in q['jobs']))}
    assert report['counts']==summary
    return summary
