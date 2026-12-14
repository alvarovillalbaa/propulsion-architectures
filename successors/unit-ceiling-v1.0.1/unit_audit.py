"""Independent complete support checks of the continuous vanishing-load theorem."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import unit_records as record

record.module('anchor_records',record.PARENT/'anchor_records.py')
old=record.module('_unit_anchor_audit',record.PARENT/'anchor_audit.py')

def independent_process():
    forbidden={record.HERE/'unit_sign.py',record.HERE/'unit_model.py',record.HERE/'study.py',record.PARENT/'anchor_model.py',record.GATE/'momentum_model.py'}
    for module in list(sys.modules.values()):
        p=getattr(module,'__file__',None)
        if p and Path(p).resolve() in forbidden:raise AssertionError('primary constructor imported')

def support(parts,L,x,t,p,strict,counts):
    curve=old.geometry(parts,'LIPSCHITZ',L,x,t,p);old.source_constraints(curve,'LIPSCHITZ',L,x,t,p,counts)
    minimum=min(P[0]*y+P[1] for a,b,T,P,*_ in curve for y in [a,b])
    assert minimum>0 if strict else minimum==0
    for a,b,T,P,*_ in curve:
        load=T if T[0]*(a+b)/2+T[1]>0 else (Q(0),Q(0))
        old.old.certify(old.old.coefficients(load,P,old.old.K[1],Q(0)),a,b,counts)
        counts['strict_gate_cells' if strict else 'zero_limit_gate_cells']+=1
    return len(curve),minimum

def verify(report,p,pin,counts):
    independent_process();source=record.cohort()
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin and report['limits']==p['limits']
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['new_measurements']==0 and report['operating_authority']=='none'
    assert len(report['queries'])==len(source)==432 and old.old.K[1]<1
    for row,(f,c,q,parent) in zip(report['queries'],source,strict=True):
        assert [row[k] for k in ['family','shape','L','epsilon','parent_status']]==[parent[k] for k in ['family','shape','L','epsilon','status']]
        assert row['parent_enclosure']==parent['enclosure'];counts['source_queries_rejoined']+=1
        if parent['status']=='INCOMPATIBLE':assert row['status']=='SOURCE_INCOMPATIBLE' and row['certificate'] is None;continue
        if Q(parent['enclosure']['upper'])<1:assert row['status']=='RETAINED_STRICT_SUBUNIT_ENCLOSURE' and row['certificate'] is None;continue
        assert Q(parent['enclosure']['upper'])==1 and f['shape']=='LIPSCHITZ';cert=row['certificate'];assert row['status']==cert['status']
        parts=old.bases(c['envelopes'],Q(q['epsilon']));x=Q(parent['jobs'][0]['J']);L=Q(c['L']);assert Q(cert['J'])==x
        tl,th,pl,ph=old.source_point(parts,x)
        if row['status']=='UNIT_CEILING_UNRESOLVED':
            reason=cert['reason']
            if reason=='ZERO_ANCHOR_SOURCE_MARGIN':assert not (0<parts[0][0]<=x<=parts[-1][1] and x>0 and L>0 and tl<=0<th and pl<=0<ph)
            else:
                assert reason in ['ZERO_LIMIT_GATE_REFUSED','TOP_EXTENSION_REFUSED'];K=1/x;t0=min(Q(1),th,L,ph/(x+K))/2
                t,power=(Q(0),Q(0)) if reason=='ZERO_LIMIT_GATE_REFUSED' else (t0,x*t0+K*t0*t0)
                old.strict_fail(old.geometry(parts,'LIPSCHITZ',L,x,t,power),cert['dual'],x,power,counts)
            continue
        assert row['status']=='UNIT_SUPREMUM_NOT_ATTAINED' and cert['exact_supremum']=='1' and cert['supremum_attained'] is False
        assert cert['zero_limit_in_strict_class'] is False and cert['all_individual_curve_peaks_strictly_below_one'] is True
        assert 0<parts[0][0]<=x<=parts[-1][1] and x>0 and L>0 and tl<=0<th and pl<=0<ph
        K,t0=Q(cert['K']),Q(cert['t_max']);assert K==1/x and t0==min(Q(1),th,L,ph/(x+K))/2
        assert 0<t0<=min(th,L,Q(1)) and x*t0+K*t0*t0<=ph
        # These inequalities prove the entire positive-t continuum under the written theorem.
        assert K*x>=old.old.K[1] and t0<=L;counts['continuous_family_parameter_certificates']+=1
        cells,minimum=support(parts,L,x,Q(0),Q(0),False,counts);assert cert['zero_limit_cells']==cells
        cells,_=support(parts,L,x,t0,x*t0+K*t0*t0,True,counts);assert cert['top_cells']==cells
        assert len(cert['sample_witnesses'])==len(p['sample_exponents'])
        for sample,n in zip(cert['sample_witnesses'],p['sample_exponents'],strict=True):
            t=Q(sample['t']);power=Q(sample['p']);eta=Q(sample['anchor_eta']);assert sample['exponent']==n and t==t0/Q(2)**n and power==x*t+K*t*t
            assert eta==x*t/power and Q(sample['one_minus_eta'])==1-eta and 0<1-eta<t/(x*x)
            cells,minimum=support(parts,L,x,t,power,True,counts);assert sample['complete_cells']==cells and Q(sample['global_power_min'])==minimum
            counts['finite_positive_load_witnesses']+=1
    summary={'queries':432,'source_states':dict(Counter(parent['status'] for _,_,_,parent in source)),
        'statuses':dict(Counter(row['status'] for row in report['queries'])),
        'unit_ceiling_targets':sum(parent['enclosure'] is not None and Q(parent['enclosure']['upper'])==1 for _,_,_,parent in source),
        'continuous_family_certificates':sum(row['status']=='UNIT_SUPREMUM_NOT_ATTAINED' for row in report['queries']),
        'finite_sample_witnesses':sum(len((row['certificate'] or {}).get('sample_witnesses',[])) for row in report['queries'])}
    assert report['counts']==summary;independent_process();return summary
