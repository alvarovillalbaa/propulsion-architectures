"""Complete cone envelopes and sharp peak bounds without choosing an interpolant."""
from fractions import Fraction as Q

def cost(x,y,shape):return abs(y-x) if shape=='LIPSCHITZ' else max(Q(0),y-x)
def needed(channels,shape,L):
    values=[(Q(0),None)]
    for k,pts in channels.items():
        values.extend(((i['lower']-j['upper']-L*cost(i['x'],j['x'],shape))/2,[k,i['id'],j['id']]) for i in pts for j in pts)
    return max(values,key=lambda x:x[0])

def cone(p,shape,L,upper,x):
    if shape=='LIPSCHITZ':
        a=(-L if x<p['x'] else L) if upper else (L if x<p['x'] else -L)
    elif shape=='NONINCREASING_LIPSCHITZ':a=(-L if x<p['x'] else Q(0)) if upper else (Q(0) if x<p['x'] else -L)
    else:raise ValueError('shape')
    b=(p['upper'] if upper else p['lower'])-a*p['x'];return a,b,p['id']

def envelope(pts,shape,L,upper):
    knots=sorted({p['x'] for p in pts});out=[]
    for left,right in zip(knots,knots[1:]):
        by_slope={}
        for p in pts:
            line=cone(p,shape,L,upper,(left+right)/2);a,b,_=line
            if a not in by_slope or (b<by_slope[a][1] if upper else b>by_slope[a][1]):by_slope[a]=line
        lines=list(by_slope.values());cuts={left,right}
        for a,b,_ in lines:
            for c,d,_ in lines:
                if a!=c:
                    x=(d-b)/(a-c)
                    if left<x<right:cuts.add(x)
        cuts=sorted(cuts)
        for lo,hi in zip(cuts,cuts[1:]):
            line=(min if upper else max)(lines,key=lambda z:z[0]*(lo+hi)/2+z[1])
            out.append([lo,hi,*line])
    return out

def line_at(pieces,x,shift=Q(0)):
    p=next(p for p in pieces if p[0]<=x<=p[1]);return p[2],p[3]+shift

def cells(pool,epsilon,upper):
    thrust=pool['T_hi' if upper else 'T_lo'];power=pool['P_lo' if upper else 'P_hi'];sign=1 if upper else -1
    knots=sorted({v for p in thrust+power for v in p[:2]});out=[]
    for left,right in zip(knots,knots[1:]):
        a,b=line_at(thrust,(left+right)/2,sign*epsilon);c,d=line_at(power,(left+right)/2,-sign*epsilon)
        cuts={left,right}
        for slope,intercept in [(a,b),(c,d)]:
            if slope and left<-intercept/slope<right:cuts.add(-intercept/slope)
        cuts=sorted(cuts)
        out.extend([lo,hi,a,b,c,d] for lo,hi in zip(cuts,cuts[1:]))
    return out

def ratio(x,a,b,c,d):return x*max(Q(0),a*x+b)/(c*x+d)
def D(x,a,b,c,d):return a*c*x*x+2*a*d*x+b*d

def maximum(parts,bits=80):
    best=Q(0);upper=Q(0);witness=None;critical=limits=0
    for left,right,a,b,c,d in parts:
        mid=(left+right)/2
        if a*mid+b<=0:continue
        if c*mid+d<=0:raise ValueError('nonpositive denominator interior')
        def admit(x,value,hi,kind):
            nonlocal best,upper,witness
            if value>best or witness is None:best=value;witness={'J':x,'value':value,'kind':kind}
            upper=max(upper,hi,value)
        for x,near in [(left,left+(right-left)/2**bits),(right,right-(right-left)/2**bits)]:
            if c*x+d>0:
                v=ratio(x,a,b,c,d);admit(x,v,v,'POINT')
            else:
                assert c!=0 and (a*x+b==0 or x==0)
                value=ratio(near,a,b,c,d);limit=x*a/c if a*x+b==0 else b/c
                admit(near,value,limit,'ONE_SIDED_LIMIT');limits+=1
        if a<0 and D(left,a,b,c,d)>0>D(right,a,b,c,d):
            lo,hi=left,right
            for _ in range(bits):
                m=(lo+hi)/2;v=D(m,a,b,c,d)
                if not v:lo=hi=m;break
                if v>0:lo=m
                else:hi=m
            if lo==hi:value=bound=ratio(lo,a,b,c,d)
            else:
                value=ratio((lo+hi)/2,a,b,c,d);bound=hi*max(a*lo+b,a*hi+b)/min(c*lo+d,c*hi+d)
            admit((lo+hi)/2,value,bound,'INTERIOR_MAXIMUM');critical+=1
    return {'lower':best,'upper':upper,'witness':witness,'interior_maxima':critical,'one_sided_limits':limits,'positive_cells':sum((a*(l+r)/2+b)>0 for l,r,a,b,c,d in parts)}

def unbounded_witness(parts):
    for left,right,a,b,c,d in parts:
        for x in [left,(left+right)/2,right]:
            if x>0 and a*x+b>0 and c*x+d<=0:return {'J':x,'thrust_upper':a*x+b,'power_lower':c*x+d}
    return None

def query(pool,channels,shape,L,epsilon,bits):
    required,witness=needed(channels,shape,L)
    if epsilon<required:return {'epsilon':epsilon,'status':'INCOMPATIBLE','required_epsilon':required,'obstruction':witness}
    lowparts=cells(pool,epsilon,False);highparts=cells(pool,epsilon,True);low=maximum(lowparts,bits)
    pole=unbounded_witness(highparts)
    if pole:return {'epsilon':epsilon,'status':'UNBOUNDED_PEAK_SUPREMUM','required_epsilon':required,'minimum_peak':low,'unbounded_witness':pole,'maximum_peak':None}
    high=maximum(highparts,bits)
    assert low['lower']<=high['upper']
    return {'epsilon':epsilon,'status':'FINITE_PEAK_RANGE','required_epsilon':required,'minimum_peak':low,'unbounded_witness':None,'maximum_peak':high}
