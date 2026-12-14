"""Independent polynomial branch cover and complete primal verification."""
from collections import Counter
from fractions import Fraction as Q
import coupled_records as record

record.module('momentum_records',record.PARENT/'momentum_records.py')
old=record.module('_coupled_old_audit',record.PARENT/'momentum_audit.py')
PI=(2/old.K[1],2/old.K[0])

def cells(pool,e):
    knots=sorted(set(Q(seg[i]) for name in ['T_lo','T_hi','P_lo','P_hi'] for seg in pool[name] for i in [0,1]));out=[]
    for a,b in zip(knots,knots[1:]):
        lines=[]
        for name in ['T_lo','T_hi','P_lo','P_hi']:
            lines.append(old.segment(pool[name],(a+b)/2,e if name in ['T_hi','P_hi'] else -e))
        out.append((a,b,*lines))
    return out

def coefficients(c,r,pi):
    _,_,(a,b),(d,f),(g,h),_=c
    result={'ZERO_T':[-f,-d,Q(0),Q(0)]}
    if r>0:
        result['POWER']=[r*h,r*g-f,-d,Q(0)]
        result['LOW_T']=[b,a,-pi*(1-r)/(2*r**2),Q(0)]
        result['CROSS']=[h,g,Q(0),-pi*(1-r)/(2*r**3)]
    return result

def branch_check(poly,l,h,counts):
    # CROSS is concave on nonnegative J;other branches are at most quadratic.
    assert l>=0 and poly[3]<=0
    probes=[l,h]
    if poly[3]:assert poly[2]==0
    elif poly[2]>0:
        vertex=-poly[1]/(2*poly[2])
        if l<vertex<h:probes.append(vertex)
    assert min(old.eval_poly(poly,x) for x in probes)>=0
    counts['exact_branch_polynomials']+=1

def relaxation_check(obj,parts,tol,counts):
    lo,hi=Q(obj['lower']),Q(obj['upper']);assert 0<=lo<=hi<=1 and hi-lo<=tol
    bycell={i:[] for i in range(len(parts))}
    for i,a,b,kind in obj['partition']:
        assert isinstance(i,int) and i in bycell;a,b=Q(a),Q(b);bycell[i].append((a,b))
        assert parts[i][0]<=a<b<=parts[i][1]
        if kind=='UNIVERSAL':assert hi==1
        else:
            assert hi<1;poly=coefficients(parts[i],hi,PI[1])[kind]
            branch_check(poly,a,b,counts)
        counts['upper_cover_leaves']+=1
    for i,ranges in bycell.items():
        ranges.sort();assert ranges and ranges[0][0]==parts[i][0] and ranges[-1][1]==parts[i][1]
        assert all(x[1]==y[0] for x,y in zip(ranges,ranges[1:]));counts['base_cells']+=1
    if hi==0:assert lo==0 and obj['lower_dual'] is None and obj['bisections']==0
    else:
        assert obj['bisections']>0
        dual=obj['lower_dual'];i=dual['cell'];x=Q(dual['J']);assert isinstance(i,int) and 0<=i<len(parts) and parts[i][0]<=x<=parts[i][1] and x>0
        assert dual['kind']==('POSITIVE_RELAXATION' if lo==0 else 'EXCEEDS_R')
        assert all(old.eval_poly(c,x)<0 for c in coefficients(parts[i],lo,PI[0]).values());counts['strict_relaxation_duals']+=1

def primal_check(obj,parts,alpha,counts):
    assert Q(obj['alpha'])==alpha;beta=Q(obj['beta']);floor=Q(obj['strict_power_floor']);assert 0<=beta<=1 and floor>0
    expected_floor=min(Q(1,2**40),min(u[0]*x+u[1] for a,b,tl,th,p,u in parts for x in [a,b])/2)
    assert floor==expected_floor
    whole=[]
    for a,b,tl,th,pl,ph in parts:
        t=(tl[0]+alpha*(th[0]-tl[0]),tl[1]+alpha*(th[1]-tl[1]));p=(pl[0]+beta*(ph[0]-pl[0]),pl[1]+beta*(ph[1]-pl[1]))
        assert min(p[0]*x+p[1] for x in [a,b])>=floor
        cut=-t[1]/t[0] if t[0] else a;ends=sorted({a,b}|({cut} if a<cut<b else set()))
        for l,h in zip(ends,ends[1:]):
            load=t if t[0]*(l+h)/2+t[1]>0 else (Q(0),Q(0))
            old.certify(old.coefficients(load,p,old.K[1],Q(0)),l,h,counts);whole.append((l,h,t,p));counts['primal_gate_cells']+=1
    assert obj['complete_gate_cells']==len(whole)
    x=Q(obj['J']);assert parts[0][0]<=x<=parts[-1][1]
    l,h,t,p=next(c for c in whole if c[0]<=x<=c[1]);eta=x*max(Q(0),t[0]*x+t[1])/(p[0]*x+p[1])
    assert eta==Q(obj['eta']) and 0<=eta<=1;counts['primal_point_witnesses']+=1
    return eta

def verify(report,p,pin,counts):
    source=record.load(record.PEAK/'results/study.json');admission=record.load(record.PARENT/'results/study.json')
    expected=[(f,c,q) for f in source['families'] for c in f['caps'] for q in c['queries']]
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['limits']==p['limits']
    assert report['new_measurements']==0 and report['operating_authority']=='none' and len(report['queries'])==len(expected)==432
    for row,(f,c,q),gate in zip(report['queries'],expected,admission['queries'],strict=True):
        assert [row[k] for k in ['family','shape','L','epsilon','parent_status']]==[f['id'],f['shape'],c['L'],q['epsilon'],q['status']]
        counts['queries']+=1
        if q['status']=='INCOMPATIBLE':assert row['status']=='INCOMPATIBLE' and row['coupled'] is None;counts['incompatible']+=1;continue
        assert row['status']=='COMPATIBLE' and gate['quantifiers']['forall_T_exists_P'] is True
        obj=row['coupled'];assert obj['minimum_peak']==q['minimum_peak']
        parts=cells(c['envelopes'],Q(q['epsilon']));relaxation_check(obj['relaxation'],parts,Q(p['relaxation_tolerance']),counts)
        assert len(obj['primals'])==len(p['thrust_blends'])
        values=[primal_check(primal,parts,Q(alpha),counts) for primal,alpha in zip(obj['primals'],p['thrust_blends'],strict=True)]
        best=max(range(len(values)),key=lambda i:values[i]);assert obj['best_primal']==best
        assert Q(obj['supremum_lower'])==values[best] and Q(obj['supremum_upper'])==Q(obj['relaxation']['upper'])
        gap=Q(obj['supremum_upper'])-Q(obj['supremum_lower']);assert gap==Q(obj['gap_upper'])>=0
        assert obj['status']==('ENCLOSED_WITHIN_DECLARED_GAP' if gap<=Q(p['resolution_gap']) else 'ENCLOSED_UNRESOLVED_GAP')
        counts['compatible']+=1
    summary={'queries':432,'incompatible':317,'compatible':115,'whole_curve_primals':575,
        'gap_statuses':dict(Counter(q['coupled']['status'] for q in report['queries'] if q['coupled'])),
        'relaxation_upper_strictly_below_one':sum(Q(q['coupled']['supremum_upper'])<1 for q in report['queries'] if q['coupled'])}
    assert report['counts']==summary
    return summary
