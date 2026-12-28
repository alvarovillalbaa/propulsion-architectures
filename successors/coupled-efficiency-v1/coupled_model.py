"""Certified continuous pointwise relaxation and complete-curve primals."""
from fractions import Fraction as Q
import coupled_records as record

record.module('momentum_records',record.PARENT/'momentum_records.py')
gate=record.module('_coupled_gate',record.PARENT/'momentum_model.py')
peak=record.module('_coupled_peak',record.PEAK/'peak_math.py')
PI=(2/gate.K[1],2/gate.K[0])

def base_cells(pool,e):
    edges=sorted({Q(s[i]) for pieces in pool.values() for s in pieces for i in [0,1]});out=[]
    for l,h in zip(edges,edges[1:]):
        lines=[gate.at(pool[n],(l+h)/2,e if n.endswith('hi') else -e) for n in ['T_lo','T_hi','P_lo','P_hi']]
        out.append((l,h,*lines))
    return out

def branches(cell,r,pi):
    l,h,(a,b),(c,d),(v,w),u=cell
    out={'ZERO_T':[-d,-c,Q(0),Q(0)]}
    if r:
        out.update(POWER=[r*w,r*v-d,-c,Q(0)],
            LOW_T=[b,a,-pi*(1-r)/(2*r*r),Q(0)],
            CROSS=[w,v,Q(0),-pi*(1-r)/(2*r**3)])
    return out

def nonnegative(c,l,h):
    return all(gate.interval(c,a,b)[0]>=0 for a,b in [(l,l),(h,h),*gate.critical(c,l,h)])

def relaxation_oracle(parts,r):
    leaves=[];nodes=0
    def visit(index,l,h,depth):
        nonlocal nodes
        nodes+=1
        if nodes>200000 or depth>80:raise ArithmeticError('relaxation resource/sign cap')
        if r==1:leaves.append([index,l,h,'UNIVERSAL']);return None
        lower=branches(parts[index],r,PI[1]);upper=branches(parts[index],r,PI[0])
        for name,c in lower.items():
            if nonnegative(c,l,h):leaves.append([index,l,h,name]);return None
        for x in [l,(l+h)/2,h]:
            if x>0 and all(gate.value(c,x)<0 for c in upper.values()):return {'cell':index,'J':x,'kind':'POSITIVE_RELAXATION' if r==0 else 'EXCEEDS_R'}
        m=(l+h)/2
        return visit(index,l,m,depth+1) or visit(index,m,h,depth+1)
    for i,part in enumerate(parts):
        witness=visit(i,part[0],part[1],0)
        if witness:return False,witness,None
    return True,None,leaves

def relaxation(parts,tolerance):
    ok,witness,leaves=relaxation_oracle(parts,Q(0))
    if ok:return {'lower':Q(0),'upper':Q(0),'lower_dual':None,'partition':leaves,'bisections':0}
    lo=Q(0);hi=Q(1);steps=0
    while hi-lo>tolerance:
        m=(lo+hi)/2;ok,w,p=relaxation_oracle(parts,m);steps+=1
        if ok:hi=m
        else:lo=m;witness=w
    ok,_,leaves=relaxation_oracle(parts,hi);assert ok
    return {'lower':lo,'upper':hi,'lower_dual':witness,'partition':leaves,'bisections':steps}

def blend(parts,alpha,beta):
    out=[]
    for l,h,tl,th,pl,ph in parts:
        T=tuple((1-alpha)*a+alpha*b for a,b in zip(tl,th));P=tuple((1-beta)*a+beta*b for a,b in zip(pl,ph))
        zero=-T[1]/T[0] if T[0] else l;cuts=[l,zero,h] if l<zero<h else [l,h]
        for a,b in zip(cuts,cuts[1:]):out.append((a,b,T,P,ph))
    return out

def feasible(parts,alpha,beta,floor):
    curve=blend(parts,alpha,beta)
    if min(P[0]*x+P[1] for l,h,T,P,U in curve for x in [l,h])<floor:return False
    clipped=[(l,h,T if T[0]*(l+h)/2+T[1]>0 else (Q(0),Q(0)),P,U) for l,h,T,P,U in curve]
    return gate.oracle(clipped,Q(0))[0]

def primal(parts,alpha,tolerance):
    floor=min(Q(1,2**40),min(ph[0]*x+ph[1] for l,h,tl,th,pl,ph in parts for x in [l,h])/2)
    assert floor>0 and feasible(parts,alpha,Q(1),floor)
    lo=Q(0);hi=Q(1)
    if feasible(parts,alpha,lo,floor):hi=lo
    else:
        while hi-lo>tolerance:
            m=(lo+hi)/2
            if feasible(parts,alpha,m,floor):hi=m
            else:lo=m
    curve=blend(parts,alpha,hi)
    maximum=peak.maximum([[l,h,*T,*P] for l,h,T,P,U in curve],80)
    witness=maximum['witness']
    if witness is None:witness={'J':parts[0][0],'value':Q(0)}
    return {'alpha':alpha,'beta':hi,'strict_power_floor':floor,'J':witness['J'],'eta':witness['value'],'complete_gate_cells':len(curve)}

def query(parts,minimum,settings):
    relaxed=relaxation(parts,Q(settings['relaxation_tolerance']))
    candidates=[primal(parts,Q(a),Q(settings['blend_tolerance'])) for a in settings['thrust_blends']]
    best=max(range(len(candidates)),key=lambda i:candidates[i]['eta']);inner=candidates[best]['eta'];outer=relaxed['upper']
    assert 0<=inner<=outer<=1
    gap=outer-inner
    return {'status':'ENCLOSED_WITHIN_DECLARED_GAP' if gap<=Q(settings['resolution_gap']) else 'ENCLOSED_UNRESOLVED_GAP',
        'minimum_peak':minimum,'relaxation':relaxed,'primals':candidates,'best_primal':best,'supremum_lower':inner,'supremum_upper':outer,'gap_upper':gap}
