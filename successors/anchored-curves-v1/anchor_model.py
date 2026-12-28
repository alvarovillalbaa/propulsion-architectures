"""Exact anchored extension criterion and minimum anchor power brackets."""
from fractions import Fraction as Q
import anchor_records as record

record.module('momentum_records',record.GATE/'momentum_records.py')
gate=record.module('_anchor_gate',record.GATE/'momentum_model.py')
PI=(2/gate.K[1],2/gate.K[0])

def bases(pool,e):
    knots=sorted({Q(s[i]) for pieces in pool.values() for s in pieces for i in [0,1]})
    return [(a,b,*[gate.at(pool[n],(a+b)/2,e if n.endswith('hi') else -e) for n in ['T_lo','T_hi','P_lo','P_hi']]) for a,b in zip(knots,knots[1:])]

def point(parts,x):
    a,b,*lines=next(z for z in parts if z[0]<=x<=z[1]);return [m*x+c for m,c in lines]

def curves(parts,shape,L,x,t,p):
    out=[]
    for a,b,tl,th,pl,ph in parts:
        cuts=sorted({a,b}|({x} if a<x<b else set()))
        for l,h in zip(cuts,cuts[1:]):
            left=(l+h)/2<x
            ts=L if left and shape=='LIPSCHITZ' else Q(0) if left else -L
            ps=-L if left else L if shape=='LIPSCHITZ' else Q(0)
            tc=(ts,t-ts*x);pc=(ps,p-ps*x);edges={l,h}
            for (m,c),(v,w) in [(tl,tc),(ph,pc)]:
                if m!=v:
                    z=(w-c)/(m-v)
                    if l<z<h:edges.add(z)
            edges=sorted(edges)
            for u,v in zip(edges,edges[1:]):
                mid=(u+v)/2;T=max([tl,tc],key=lambda line:line[0]*mid+line[1]);P=min([ph,pc],key=lambda line:line[0]*mid+line[1])
                z=-T[1]/T[0] if T[0] else u;sub=[u,z,v] if u<z<v else [u,v]
                out.extend((s,r,T,P,ph) for s,r in zip(sub,sub[1:]))
    return out

def evaluate(parts,shape,L,x,t,p):
    constructed=curves(parts,shape,L,x,t,p)
    if p<=0:return False,{'cell':None,'J':x,'reason':'NONPOSITIVE_ANCHOR_POWER'},constructed
    clipped=[(a,b,T if T[0]*(a+b)/2+T[1]>0 else (Q(0),Q(0)),P,U) for a,b,T,P,U in constructed]
    okay,dual=gate.oracle(clipped,Q(0));return okay,dual,constructed

def ideal_upper(x,t):
    if t<=0:return Q(0)
    radical=gate.old.root(x*x+8*t/PI[0],128)[1]
    return t*(x+radical)/2

def balance(parts,x):
    tl,th,pl,ph=point(parts,x);low=max(Q(0),tl);high=th;assert x>0 and high>0
    if pl<=0:return {'rule':'NONPOSITIVE_SOURCE_POWER','t':low if low>0 else high/2**20,'bracket':None}
    if ideal_upper(x,low)>=pl:return {'rule':'LOWER_ENDPOINT','t':low,'bracket':None}
    if ideal_upper(x,high)<=pl:return {'rule':'UPPER_ENDPOINT','t':high,'bracket':None}
    a,b=low,high
    for _ in range(80):
        m=(a+b)/2
        if ideal_upper(x,m)<=pl:a=m
        else:b=m
    return {'rule':'BALANCE_LOWER_BRACKET','t':a,'bracket':[a,b]}

def seeds(parts,parent):
    obj=parent['coupled'];r=Q(obj['relaxation']['lower']);x=Q(obj['relaxation']['lower_dual']['J']);assert r>0
    tl,th,pl,ph=point(parts,x);A=r*pl/x;B=PI[0]*x*x*(1-r)/(2*r*r)
    low=max(Q(0),tl,A);high=min(th,B);assert low<=high and high>0
    t=(low+high)/2;lower=max(pl,ideal_upper(x,t));upper=min(ph,x*t/r);assert lower<=upper
    p=(lower+upper)/2;assert p>0 and x*t/p>r
    output=[{'kind':'RELAXATION_DUAL','J':x,'t':t,'p':p,'balance':None}]
    old=obj['primals'][obj['best_primal']];x=Q(old['J']);tl,th,pl,ph=point(parts,x)
    balanced=balance(parts,x);t=balanced['t'];p=max(pl,ideal_upper(x,t));assert p>0 and p<=ph
    output.append({'kind':'BALANCE_AT_PARENT_POINT','J':x,'t':t,'p':p,'balance':balanced})
    alpha,beta=Q(old['alpha']),Q(old['beta']);t=tl+alpha*(th-tl);p=pl+beta*(ph-pl)
    assert x*t/p==Q(old['eta']) and t>0 and p>0
    output.append({'kind':'PARENT_BEST_POINT','J':x,'t':t,'p':p,'balance':None})
    return output

def solve(parts,shape,L,seed,tolerance):
    x,t,p=seed['J'],seed['t'],seed['p'];tl,th,pl,ph=point(parts,x)
    assert x>0 and max(Q(0),tl)<=t<=th and t>0 and pl<=p<=ph
    proposal_ok,proposal_dual,proposal_curve=evaluate(parts,shape,L,x,t,p)
    lower=max(Q(0),pl);ok,dual,_=evaluate(parts,shape,L,x,t,lower);steps=0
    if ok:upper=lower;dual=None
    else:
        upper=p if proposal_ok else ph
        assert evaluate(parts,shape,L,x,t,upper)[0]
        while upper-lower>tolerance:
            m=(lower+upper)/2;good,w,_=evaluate(parts,shape,L,x,t,m);steps+=1
            if good:upper=m
            else:lower=m;dual=w
    good,_,curve=evaluate(parts,shape,L,x,t,upper);assert good and upper>0
    return {**seed,'proposal_status':'EXTENDABLE' if proposal_ok else 'NO_EXTENSION','proposal_dual':proposal_dual,
        'proposal_eta':x*t/p,'proposal_cells':len(proposal_curve),'minimum_p_lower':lower,'minimum_p_upper':upper,
        'minimum_p_lower_dual':dual,'minimum_p_bisections':steps,'eta_witness':x*t/upper,'complete_cells':len(curve)}
