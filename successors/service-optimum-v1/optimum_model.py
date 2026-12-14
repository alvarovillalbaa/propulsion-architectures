"""Continuous service-aware ratio covers and complete anchored lower witnesses."""
from fractions import Fraction as Q
import optimum_records as record

record.module('service_records',record.PARENT/'service_records.py')
service=record.module('_optimum_service',record.PARENT/'service_model.py')
anchor=service.anchor;PI=anchor.PI

def branches(cell,r,pi,sigma):
    l,h,(a,b),(c,d),(v,w),u=cell;assert 0<r<1
    return {'ZERO_T':[-d,-c,Q(0),Q(0)],'POWER':[r*w,r*v-d,-c,Q(0)],
        'LOW_T':[b,a,-pi*(1-r)/(2*r*r),Q(0)],'CROSS':[w,v,Q(0),-pi*(1-r)/(2*r**3)],
        'SOURCE_SERVICE':[sigma,-d,-c,Q(0)],'IDEAL_SERVICE':[sigma,Q(0),Q(0),-pi*(1-r)/(2*r*r)]}

def positive_quadratic(poly,l,h):
    assert poly[3]==0;probes=[l,h]
    if poly[2]>0:
        x=-poly[1]/(2*poly[2])
        if l<x<h:probes.append(x)
    return min(service.sign.value(poly,x) for x in probes)>0

def oracle(parts,r,sigma,node_cap,depth_cap):
    leaves=[];nodes=0
    lower=[branches(cell,r,PI[1],sigma) for cell in parts];upper=[branches(cell,r,PI[0],sigma) for cell in parts]
    def visit(i,l,h,depth):
        nonlocal nodes
        nodes+=1
        if nodes>node_cap or depth>depth_cap:raise ArithmeticError('service cover resource/sign cap')
        for name,poly in lower[i].items():
            valid=positive_quadratic(poly,l,h) if name=='SOURCE_SERVICE' else service.sign.nonnegative(poly,l,h)
            if valid:leaves.append([i,l,h,name]);return None
        probes={l,(l+h)/2,h};source=upper[i]['SOURCE_SERVICE']
        if source[2]>0:
            x=-source[1]/(2*source[2])
            if l<=x<=h:probes.add(x)
        for x in sorted(probes):
            if x>0 and all(service.sign.value(poly,x)<=0 if name=='SOURCE_SERVICE' else service.sign.value(poly,x)<0 for name,poly in upper[i].items()):return {'cell':i,'J':x}
        middle=(l+h)/2
        return visit(i,l,middle,depth+1) or visit(i,middle,h,depth+1)
    for i,cell in enumerate(parts):
        witness=visit(i,cell[0],cell[1],0)
        if witness:return False,witness,None
    return True,None,leaves

def relaxation(parts,sigma,parent_upper,settings):
    lo=Q(0);hi=parent_upper;dual=None;steps=0
    while hi-lo>Q(settings['relaxation_tolerance']):
        middle=(lo+hi)/2;okay,w,_=oracle(parts,middle,sigma,settings['cover_node_cap'],settings['cover_depth_cap']);steps+=1
        if okay:hi=middle
        else:lo=middle;dual=w
    okay,_,leaves=oracle(parts,hi,sigma,settings['cover_node_cap'],settings['cover_depth_cap']);assert okay
    return {'lower':lo,'upper':hi,'lower_dual':dual,'bisections':steps},leaves

def solve(parts,shape,L,x,t,tolerance):
    tl,th,pl,ph=anchor.point(parts,x);assert 0<t<=th and t>=tl
    low=max(Q(0),pl);high=ph;okay,dual,_=service.check(parts,shape,L,x,t,low);steps=0
    if okay:high=low;dual=None
    else:
        assert service.check(parts,shape,L,x,t,high)[0]
        while high-low>tolerance:
            middle=(low+high)/2;good,w,_=service.check(parts,shape,L,x,t,middle);steps+=1
            if good:high=middle
            else:low=middle;dual=w
    okay,_,curve=service.check(parts,shape,L,x,t,high);assert okay
    minimum=min(P[0]*y+P[1] for a,b,T,P,U in curve for y in [a,b]);assert minimum>0
    return {'J':x,'CT':t,'service':x*t,'minimum_p_lower':low,'minimum_p_upper':high,'lower_dual':dual,
        'bisections':steps,'complete_cells':len(curve),'global_power_min':minimum,'efficiency_witness':x*t/high}

def query(parts,shape,L,sigma,parent,settings):
    relaxed,leaves=relaxation(parts,sigma,Q(parent['enclosure']['upper']),settings);job=None
    if relaxed['lower_dual'] is not None:
        r=relaxed['lower'];x=Q(relaxed['lower_dual']['J']);tl,th,pl,ph=anchor.point(parts,x)
        bottom=max(tl,sigma/x,r*pl/x,Q(0));top=min(th,PI[0]*x*x*(1-r)/(2*r*r));assert 0<bottom<=top
        t=(bottom+top)/2;job=solve(parts,shape,L,x,t,Q(settings['power_tolerance']));assert job['service']>=sigma
    old=Q(parent['enclosure']['lower']);candidate=Q(0) if job is None else job['efficiency_witness'];lower=max(old,candidate);upper=relaxed['upper'];assert 0<lower<=upper<1
    gap=upper-lower
    return {'relaxation':relaxed,'new_anchor':job,'lower_source':'NEW_ANCHOR' if candidate>old else 'PARENT',
        'enclosure':{'lower':lower,'upper':upper,'gap':gap,'status':'WITHIN_DECLARED_GAP' if gap<=Q(settings['resolution_gap']) else 'UNRESOLVED_GAP'}},leaves
