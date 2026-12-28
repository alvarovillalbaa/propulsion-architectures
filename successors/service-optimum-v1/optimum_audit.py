"""Separate service-aware cover polynomials and complete anchored primal checks."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import optimum_records as record

record.module('anchor_records',record.ANCHOR/'anchor_records.py')
old=record.module('_optimum_anchor_audit',record.ANCHOR/'anchor_audit.py')
PI=(2/old.old.K[1],2/old.old.K[0])

def independent_process():
    forbidden={record.HERE/'optimum_model.py',record.HERE/'study.py',record.PARENT/'service_model.py',record.ANCHOR/'anchor_model.py',record.GATE/'momentum_model.py',record.OWNER/'successors/unit-ceiling-v1.0.1/unit_sign.py'}
    for module in list(sys.modules.values()):
        p=getattr(module,'__file__',None)
        if p and Path(p).resolve() in forbidden:raise AssertionError('primary constructor/sign optimizer imported')

def coefficients(cell,r,pi,sigma):
    _,_,(a,b),(d,f),(g,h),_=cell
    return {'ZERO_T':[-f,-d,Q(0),Q(0)],'POWER':[r*h,r*g-f,-d,Q(0)],
        'LOW_T':[b,a,-pi*(1-r)/(2*r**2),Q(0)],'CROSS':[h,g,Q(0),-pi*(1-r)/(2*r**3)],
        'SOURCE_SERVICE':[sigma,-f,-d,Q(0)],'IDEAL_SERVICE':[sigma,Q(0),Q(0),-pi*(1-r)/(2*r**2)]}

def branch_check(poly,l,h,strict,counts):
    assert l>0 and poly[3]<=0;points=[l,h]
    if poly[3]:assert poly[2]==0
    elif poly[2]>0:
        vertex=-poly[1]/(2*poly[2])
        if l<vertex<h:points.append(vertex)
    minimum=min(old.old.eval_poly(poly,x) for x in points)
    assert minimum>0 if strict else minimum>=0
    counts['strict_source_service_branches' if strict else 'closed_upper_branches']+=1

def cover_check(obj,parts,sigma,leaves,settings,counts):
    lo,hi=Q(obj['lower']),Q(obj['upper']);assert 0<=lo<=hi<1 and hi-lo<=Q(settings['relaxation_tolerance'])
    assert obj['bisections']>0;bycell={i:[] for i in range(len(parts))}
    for i,l,h,kind in leaves:
        assert isinstance(i,int) and i in bycell;l,h=Q(l),Q(h);assert parts[i][0]<=l<h<=parts[i][1]
        poly=coefficients(parts[i],hi,PI[1],sigma)[kind];branch_check(poly,l,h,kind=='SOURCE_SERVICE',counts);bycell[i].append((l,h));counts['upper_cover_leaves']+=1
    for i,ranges in bycell.items():
        ranges.sort();assert ranges and ranges[0][0]==parts[i][0] and ranges[-1][1]==parts[i][1]
        assert all(a[1]==b[0] for a,b in zip(ranges,ranges[1:]));counts['whole_base_cells_covered']+=1
    dual=obj['lower_dual']
    if lo==0:assert dual is None
    else:
        assert dual is not None;i=dual['cell'];x=Q(dual['J']);assert isinstance(i,int) and 0<=i<len(parts) and parts[i][0]<=x<=parts[i][1] and x>0
        for name,poly in coefficients(parts[i],lo,PI[0],sigma).items():
            value=old.old.eval_poly(poly,x);assert value<=0 if name=='SOURCE_SERVICE' else value<0
        counts['strict_pointwise_relaxation_duals']+=1

def primal_check(j,parts,shape,L,sigma,relaxed,settings,counts):
    r=Q(relaxed['lower']);x,t,lo,hi=map(Q,[j[k] for k in ['J','CT','minimum_p_lower','minimum_p_upper']]);assert x==Q(relaxed['lower_dual']['J']) and r>0
    tl,th,pl,ph=old.source_point(parts,x);bottom=max(tl,sigma/x,r*pl/x,Q(0));top=min(th,PI[0]*x*x*(1-r)/(2*r*r));assert t==(bottom+top)/2
    assert 0<t<=th and t>=tl and Q(j['service'])==x*t>=sigma and max(Q(0),pl)<=lo<=hi<=ph and hi-lo<=Q(settings['power_tolerance'])
    curve=old.geometry(parts,shape,L,x,t,hi);old.source_constraints(curve,shape,L,x,t,hi,counts);old.complete_pass(curve,counts)
    minimum=min(P[0]*y+P[1] for a,b,T,P,*_ in curve for y in [a,b]);assert minimum>0 and minimum==Q(j['global_power_min']) and len(curve)==j['complete_cells']
    if lo==hi:assert lo==max(Q(0),pl) and j['lower_dual'] is None and j['bisections']==0
    else:assert j['bisections']>0;old.strict_fail(old.geometry(parts,shape,L,x,t,lo),j['lower_dual'],x,lo,counts)
    eta=x*t/hi;assert Q(j['efficiency_witness'])==eta;counts['complete_new_anchor_witnesses']+=1;return eta

def verify(report,covers,settings,pin,counts):
    independent_process();source=record.cohort();assert len(report['queries'])==len(source)==432
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin and report['limits']==settings['limits']
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['new_measurements']==0 and report['operating_authority']=='none'
    offset=0
    for qi,(row,(f,c,q,parent)) in enumerate(zip(report['queries'],source,strict=True)):
        assert [row[k] for k in ['family','shape','L','epsilon','parent_status']]==[parent[k] for k in ['family','shape','L','epsilon','parent_status']]
        assert row['source_enclosure']==parent['source_enclosure'] and row['capacity']==parent['capacity'] and len(row['views'])==len(parent['views'])==4;counts['source_queries_rejoined']+=1
        parts=None if row['capacity'] is None else old.bases(c['envelopes'],Q(q['epsilon']))
        for si,(v,prior) in enumerate(zip(row['views'],parent['views'],strict=True)):
            assert v['sigma']==prior['sigma'] and v['parent_status']==prior['status'] and v['parent_enclosure']==prior['enclosure'];counts['floor_views_rejoined']+=1
            if prior['enclosure'] is None:assert v=={'sigma':prior['sigma'],'parent_status':prior['status'],'parent_enclosure':None,'status':prior['status'],'optimization':None};continue
            sigma=Q(v['sigma']);obj=v['optimization'];relaxed=obj['relaxation'];assert relaxed['cover_offset']==offset
            n=relaxed['cover_count'];assert isinstance(n,int) and n>0 and offset+n<=len(covers);selected=covers[offset:offset+n];offset+=n
            assert all(leaf[:2]==[qi,si] for leaf in selected);cover_check(relaxed,parts,sigma,[leaf[2:] for leaf in selected],settings,counts)
            eta=Q(0)
            if relaxed['lower_dual'] is not None:assert obj['new_anchor'] is not None;eta=primal_check(obj['new_anchor'],parts,f['shape'],Q(c['L']),sigma,relaxed,settings,counts)
            else:assert obj['new_anchor'] is None
            previous=Q(prior['enclosure']['lower']);lower=max(previous,eta);upper=Q(relaxed['upper']);gap=upper-lower;assert 0<lower<=upper<=Q(prior['enclosure']['upper'])<1
            status='WITHIN_DECLARED_GAP' if gap<=Q(settings['resolution_gap']) else 'UNRESOLVED_GAP'
            assert obj['lower_source']==('NEW_ANCHOR' if eta>previous else 'PARENT') and obj['enclosure']=={'lower':str(lower),'upper':str(upper),'gap':str(gap),'status':status} and v['status']==status;counts['whole_class_enclosures']+=1
    assert offset==len(covers)
    flat=[v for row in report['queries'] for v in row['views']];good=[v for v in flat if v['optimization']]
    summary={'source_queries':432,'service_floor_views':1728,'optimized_admitted_views':len(good),'view_statuses':dict(Counter(v['status'] for v in flat)),
        'upper_cover_leaves':len(covers),'new_complete_anchor_witnesses':sum(v['optimization']['new_anchor'] is not None for v in good),
        'strict_lower_improvements':sum(Q(v['optimization']['enclosure']['lower'])>Q(v['parent_enclosure']['lower']) for v in good),
        'strict_upper_improvements':sum(Q(v['optimization']['enclosure']['upper'])<Q(v['parent_enclosure']['upper']) for v in good)}
    assert report['counts']==summary and record.digest(record.encoded(covers))==report['cover_payload_sha256'] and len(record.encoded(covers))==report['cover_payload_bytes'];independent_process();return summary
