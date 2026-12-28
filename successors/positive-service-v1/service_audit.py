"""Separate quadratic capacity duals,whole-curve gates and subunit bound checks."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import service_records as record

record.module('anchor_records',record.ANCHOR/'anchor_records.py')
old=record.module('_service_anchor_audit',record.ANCHOR/'anchor_audit.py')

def independent_process():
    forbidden={record.HERE/'service_model.py',record.HERE/'study.py',record.ANCHOR/'anchor_model.py',record.GATE/'momentum_model.py',record.PARENT/'unit_sign.py'}
    for module in list(sys.modules.values()):
        p=getattr(module,'__file__',None)
        if p and Path(p).resolve() in forbidden:raise AssertionError('primary constructor/optimizer imported')

def support(parts,shape,L,x,t,p,counts):
    curve=old.geometry(parts,shape,L,x,t,p);old.source_constraints(curve,shape,L,x,t,p,counts);old.complete_pass(curve,counts)
    minimum=min(P[0]*y+P[1] for a,b,T,P,*_ in curve for y in [a,b]);assert minimum>0
    return curve,minimum

def verify_capacity(cap,parts,shape,L,counts):
    value,x,t,p=map(Q,[cap[k] for k in ['maximum_service','J','CT','CP']]);assert parts[0][0]>0 and value>0
    for a,b,tl,(m,c),pl,ph in parts:
        # The dual polynomial value-m*y^2-c*y is nonnegative on every full cell.
        A,B=-m,-c;points=[a,b]
        if A>0:
            y=-B/(2*A)
            if a<y<b:points.append(y)
        assert min(A*y*y+B*y+value for y in points)>=0;counts['capacity_quadratic_dual_cells']+=1
    assert parts[0][0]<=x<=parts[-1][1] and x*t==value
    assert [t,p]==[old.source_point(parts,x)[i] for i in [1,3]]
    curve,_=support(parts,shape,L,x,t,p,counts);assert len(curve)==cap['complete_cells'];counts['capacity_attaining_curves']+=1

def verify_universal(bound,sigma,Jmax,counts):
    assert Q(bound['Jmax'])==Jmax and sigma>0 and Jmax>0
    r0,r1=Q(bound['radical_lower']),Q(bound['radical_upper']);k0,k1=old.old.K
    assert 1<r0<=r1 and r0*r0<=1+4*k0*sigma/Jmax**3 and r1*r1>=1+4*k1*sigma/Jmax**3
    assert Q(bound['lower'])==2/(1+r1) and Q(bound['upper'])==2/(1+r0) and 0<Q(bound['lower'])<=Q(bound['upper'])<1
    assert r1-r0<Q(1,2**120);counts['strict_subunit_universal_caps']+=1

def verify(report,p,pin,counts):
    independent_process();source=record.cohort();floors=p['service_floors']
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin and report['limits']==p['limits']
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['new_measurements']==0 and report['operating_authority']=='none'
    assert len(report['queries'])==len(source)==432
    for row,(f,c,q,parent) in zip(report['queries'],source,strict=True):
        assert [row[k] for k in ['family','shape','L','epsilon','parent_status']]==[parent[k] for k in ['family','shape','L','epsilon','status']]
        assert row['source_enclosure']==parent['parent_enclosure'] and len(row['views'])==len(floors);counts['source_queries_rejoined']+=1
        incompatible=parent['status']=='SOURCE_INCOMPATIBLE';parts=None;cap=row['capacity'];L=Q(c['L'])
        if incompatible:assert cap is None
        else:
            parts=old.bases(c['envelopes'],Q(q['epsilon']));verify_capacity(cap,parts,f['shape'],L,counts)
        for view,floor in zip(row['views'],floors,strict=True):
            assert view['sigma']==floor;counts['service_floor_views']+=1
            if incompatible:assert view=={'sigma':floor,'status':'SOURCE_INCOMPATIBLE','witness':None,'universal_cap':None,'enclosure':None};continue
            sigma=Q(floor);maximum=Q(cap['maximum_service'])
            if sigma>maximum:assert view=={'sigma':floor,'status':'SERVICE_CAPACITY_EXCEEDED','witness':None,'universal_cap':None,'enclosure':None};counts['capacity_refusals']+=1;continue
            assert view['status']=='POSITIVE_SERVICE_ENCLOSED';j=view['witness'];x,t,lo,hi=map(Q,[j[k] for k in ['J','CT','minimum_p_lower','minimum_p_upper']]);tl,th,pl,ph=old.source_point(parts,x)
            assert x==Q(cap['J']) and t==max(tl,sigma/x) and sigma<=x*t<=maximum and Q(j['service'])==x*t
            assert max(Q(0),pl)<=lo<=hi<=ph and hi-lo<=Q(p['power_tolerance'])
            curve,minimum=support(parts,f['shape'],L,x,t,hi,counts);assert j['complete_cells']==len(curve) and Q(j['global_power_min'])==minimum
            if lo==hi:assert lo==max(Q(0),pl) and j['lower_dual'] is None and j['bisections']==0
            else:
                assert j['bisections']>0;old.strict_fail(old.geometry(parts,f['shape'],L,x,t,lo),j['lower_dual'],x,lo,counts)
            verify_universal(view['universal_cap'],sigma,parts[-1][1],counts)
            eta=Q(j['efficiency_witness']);upper=min(Q(parent['parent_enclosure']['upper']),Q(view['universal_cap']['upper']))
            assert eta==x*t/hi and 0<eta<=upper<1
            assert view['enclosure']=={'lower':str(eta),'upper':str(upper),'gap':str(upper-eta),'global_optimum_claimed':False};counts['positive_service_complete_witnesses']+=1
    views=[v for row in report['queries'] for v in row['views']]
    summary={'source_queries':432,'compatible_source_classes':sum(row['capacity'] is not None for row in report['queries']),
        'service_floor_views':len(views),'view_statuses':dict(Counter(v['status'] for v in views)),
        'floor_statuses':{floor:dict(Counter(v['status'] for v in views if v['sigma']==floor)) for floor in floors}}
    assert report['counts']==summary;independent_process();return summary
