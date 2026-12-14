"""Separate affine-envelope,source-fit and complete ideal-gate readback."""
from fractions import Fraction as Q
from collections import Counter
from math import isqrt
import anchor_records as record

record.module('momentum_records',record.GATE/'momentum_records.py')
old=record.module('_anchor_old_audit',record.GATE/'momentum_audit.py')
PI=(2/old.K[1],2/old.K[0])

def bases(pool,e):
    ends=sorted(set(Q(s[i]) for name in ['T_lo','T_hi','P_lo','P_hi'] for s in pool[name] for i in [0,1]));out=[]
    for l,r in zip(ends,ends[1:]):
        out.append((l,r,*[old.segment(pool[n],(l+r)/2,e if n in ['T_hi','P_hi'] else -e) for n in ['T_lo','T_hi','P_lo','P_hi']]))
    return out

def source_point(parts,x):
    row=next(row for row in parts if row[0]<=x<=row[1]);return [m*x+b for m,b in row[2:]]

def ideal_upper(x,t):
    if t<=0:return Q(0)
    z=x*x+8*t/PI[0];s=2**128;k=isqrt(z.numerator*s*s//z.denominator);v=Q(k,s)
    if v*v<z:v+=Q(1,s)
    return t*(x+v)/2

def geometry(parts,shape,L,x,t,p):
    result=[]
    for lo,hi,tl,th,pl,ph in parts:
        base=sorted({lo,hi}|({x} if lo<x<hi else set()))
        for a,b in zip(base,base[1:]):
            left=b<=x
            ts=(L if shape=='LIPSCHITZ' else Q(0)) if left else -L
            ps=-L if left else (L if shape=='LIPSCHITZ' else Q(0))
            tline=(ts,t-ts*x);pline=(ps,p-ps*x)
            splits={a,b}
            for f,g in [(tl,tline),(ph,pline)]:
                if f[0]!=g[0]:
                    cross=(g[1]-f[1])/(f[0]-g[0])
                    if a<cross<b:splits.add(cross)
            for l,h in zip(sorted(splits),sorted(splits)[1:]):
                mid=(l+h)/2;T=tl if tl[0]*mid+tl[1]>=tline[0]*mid+tline[1] else tline
                P=ph if ph[0]*mid+ph[1]<=pline[0]*mid+pline[1] else pline
                points={l,h};root=-T[1]/T[0] if T[0] else l
                if l<root<h:points.add(root)
                ends=sorted(points)
                result.extend((u,v,T,P,pl,ph,tl,th) for u,v in zip(ends,ends[1:]))
    return result

def source_constraints(curve,shape,L,x,t,p,counts):
    assert curve and all(a[1]==b[0] for a,b in zip(curve,curve[1:]))
    previous=None
    for l,h,T,P,pl,ph,tl,th in curve:
        for z in [l,h]:
            assert tl[0]*z+tl[1]<=T[0]*z+T[1]<=th[0]*z+th[1]
            assert pl[0]*z+pl[1]<=P[0]*z+P[1]<=ph[0]*z+ph[1]
            counts['source_envelope_endpoint_checks']+=4
        for line in [T,P]:
            assert abs(line[0])<=L
            if shape=='NONINCREASING_LIPSCHITZ':assert line[0]<=0
        if previous:
            assert previous[0][0]*l+previous[0][1]==T[0]*l+T[1]
            assert previous[1][0]*l+previous[1][1]==P[0]*l+P[1]
        previous=T,P
    l,h,T,P,*_=next(row for row in curve if row[0]<=x<=row[1])
    assert T[0]*x+T[1]==t and P[0]*x+P[1]==p

def complete_pass(curve,counts):
    for l,h,T,P,*_ in curve:
        assert min(P[0]*z+P[1] for z in [l,h])>0
        t=T if T[0]*(l+h)/2+T[1]>0 else (Q(0),Q(0))
        old.certify(old.coefficients(t,P,old.K[1],Q(0)),l,h,counts);counts['complete_gate_cells']+=1

def strict_fail(curve,w,x,p,counts):
    assert w
    if w['reason']=='NONPOSITIVE_ANCHOR_POWER':assert p<=0 and Q(w['J'])==x and w['cell'] is None
    else:
        i=w['cell'];assert isinstance(i,int) and 0<=i<len(curve)
        l,h,T,P,*_=curve[i];z=Q(w['J']);assert l<=z<=h
        if w['reason']=='NEGATIVE_POWER':assert P[0]*z+P[1]<0
        else:
            assert w['reason']=='IDEAL_POWER_DEFICIT'
            load=T if T[0]*z+T[1]>0 else (Q(0),Q(0))
            assert old.eval_poly(old.coefficients(load,P,old.K[0],Q(0)),z)<0
    counts['strict_nonextension_duals']+=1

def verify_seeds(jobs,parts,parent):
    obj=parent['coupled'];r=Q(obj['relaxation']['lower']);x=Q(obj['relaxation']['lower_dual']['J']);tl,th,pl,ph=source_point(parts,x)
    bottom=max(Q(0),tl,r*pl/x);top=min(th,PI[0]*x*x*(1-r)/(2*r*r));t=(bottom+top)/2
    low=max(pl,ideal_upper(x,t));high=min(ph,x*t/r);power=(low+high)/2
    assert jobs[0]['kind']=='RELAXATION_DUAL' and [Q(jobs[0][k]) for k in ['J','t','p']]==[x,t,power] and jobs[0]['balance'] is None
    assert Q(jobs[0]['proposal_eta'])>r
    prior=obj['primals'][obj['best_primal']];x=Q(prior['J']);tl,th,pl,ph=source_point(parts,x);low=max(Q(0),tl);high=th
    j=jobs[1];b=j['balance'];t=Q(j['t']);assert j['kind']=='BALANCE_AT_PARENT_POINT' and Q(j['J'])==x and Q(b['t'])==t
    if b['rule']=='NONPOSITIVE_SOURCE_POWER':assert pl<=0 and t==(low if low>0 else high/2**20) and b['bracket'] is None
    elif b['rule']=='LOWER_ENDPOINT':assert pl>0 and ideal_upper(x,low)>=pl and t==low and b['bracket'] is None
    elif b['rule']=='UPPER_ENDPOINT':assert pl>0 and ideal_upper(x,low)<pl and ideal_upper(x,high)<=pl and t==high and b['bracket'] is None
    else:
        assert b['rule']=='BALANCE_LOWER_BRACKET' and pl>0
        a,c=map(Q,b['bracket']);assert low<=a==t<c<=high and c-a<=(high-low)/2**80
        assert ideal_upper(x,a)<=pl<ideal_upper(x,c)
    assert Q(j['p'])==max(pl,ideal_upper(x,t))
    j=jobs[2];alpha,beta=Q(prior['alpha']),Q(prior['beta'])
    assert j['kind']=='PARENT_BEST_POINT' and [Q(j[k]) for k in ['J','t','p']]==[x,tl+alpha*(th-tl),pl+beta*(ph-pl)]
    assert j['proposal_status']=='EXTENDABLE' and Q(j['eta_witness'])>=Q(obj['supremum_lower']) and j['balance'] is None

def verify(report,p,pin,counts):
    parents=record.load(record.PARENT/'results/study.json');source=record.load(record.PEAK/'results/study.json')
    expected=[(f,c,q) for f in source['families'] for c in f['caps'] for q in c['queries']]
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin and report['limits']==p['limits']
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['new_measurements']==0 and report['operating_authority']=='none'
    assert len(report['queries'])==len(expected)==432
    for row,(f,c,q),parent in zip(report['queries'],expected,parents['queries'],strict=True):
        assert [row[k] for k in ['family','shape','L','epsilon','parent_status']]==[f['id'],f['shape'],c['L'],q['epsilon'],q['status']];counts['queries']+=1
        if q['status']=='INCOMPATIBLE':assert row['status']=='INCOMPATIBLE' and row['jobs']==[] and row['enclosure'] is None;counts['incompatible']+=1;continue
        assert row['status']=='COMPATIBLE' and len(row['jobs'])==3
        parts=bases(c['envelopes'],Q(q['epsilon']));L=Q(c['L']);verify_seeds(row['jobs'],parts,parent)
        for j in row['jobs']:
            x,t,proposal,lo,hi=map(Q,(j['J'],j['t'],j['p'],j['minimum_p_lower'],j['minimum_p_upper']));tl,th,pl,ph=source_point(parts,x)
            assert x>0 and 0<t and tl<=t<=th and pl<=proposal<=ph and proposal>0
            assert max(Q(0),pl)<=lo<=hi<=ph and hi-lo<=Q(p['power_tolerance'])
            curve=geometry(parts,f['shape'],L,x,t,proposal);source_constraints(curve,f['shape'],L,x,t,proposal,counts)
            assert j['proposal_cells']==len(curve) and Q(j['proposal_eta'])==x*t/proposal
            if j['proposal_status']=='EXTENDABLE':assert j['proposal_dual'] is None;complete_pass(curve,counts)
            else:assert j['proposal_status']=='NO_EXTENSION';strict_fail(curve,j['proposal_dual'],x,proposal,counts)
            curve=geometry(parts,f['shape'],L,x,t,hi);source_constraints(curve,f['shape'],L,x,t,hi,counts);complete_pass(curve,counts)
            assert j['complete_cells']==len(curve) and Q(j['eta_witness'])==x*t/hi and 0<Q(j['eta_witness'])<=1
            if lo==hi:assert lo==max(Q(0),pl) and j['minimum_p_lower_dual'] is None and j['minimum_p_bisections']==0
            else:
                assert j['minimum_p_bisections']>0;strict_fail(geometry(parts,f['shape'],L,x,t,lo),j['minimum_p_lower_dual'],x,lo,counts)
            counts['anchor_jobs']+=1
        values=[Q(j['eta_witness']) for j in row['jobs']];best=max(range(3),key=lambda i:values[i]);e=row['enclosure'];old=parent['coupled']
        assert e['best_job']==best and Q(e['lower'])==values[best]>=Q(old['supremum_lower'])
        assert Q(e['upper'])==Q(old['supremum_upper']) and Q(e['gap'])==Q(e['upper'])-Q(e['lower'])>=0
        assert e['status']==('ENCLOSED_WITHIN_DECLARED_GAP' if Q(e['gap'])<=Q(p['resolution_gap']) else 'ENCLOSED_UNRESOLVED_GAP')
        counts['compatible']+=1
    queries=[q for q in report['queries'] if q['enclosure']];parents={ (q['family'],q['L'],q['epsilon']):q for q in parents['queries']}
    summary={'queries':432,'incompatible':317,'compatible':115,'anchor_jobs':345,
        'proposal_statuses':dict(Counter(j['proposal_status'] for q in queries for j in q['jobs'])),
        'local_relaxation_proposals_extendable':sum(q['jobs'][0]['proposal_status']=='EXTENDABLE' for q in queries),
        'strict_lower_bound_improvements':sum(Q(q['enclosure']['lower'])>Q(parents[q['family'],q['L'],q['epsilon']]['coupled']['supremum_lower']) for q in queries),
        'newly_resolved_parent_gaps':sum(q['enclosure']['status']=='ENCLOSED_WITHIN_DECLARED_GAP' and parents[q['family'],q['L'],q['epsilon']]['coupled']['status']=='ENCLOSED_UNRESOLVED_GAP' for q in queries),
        'gap_statuses':dict(Counter(q['enclosure']['status'] for q in queries))}
    assert report['counts']==summary;return summary
