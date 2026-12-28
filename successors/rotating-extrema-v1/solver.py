"""Primary assembly and left-to-right interval elimination."""
from fractions import Fraction as Q
from analytic import I,Influence,dtn

PI=Q('3.1415926535897932384626433832795028841971693993751')


def unpack(loads):return [{k:Q(v) for k,v in x.items()} for x in loads]


def grid(source,hypothesis,rpm,mesh,upper):
    cells=[];omega2=(PI*rpm/30)**2
    for section,h in zip(source['sections'],hypothesis['cells'],strict=True):
        a,b,EI=(Q(section[k]) for k in ('a','b','EI'))
        coefficients=list(map(Q,h['N_over_Omega2_local_coefficients']))
        def tension(x):return omega2*sum(c*(x-a)**j for j,c in enumerate(coefficients))
        for j in range(mesh):
            low,high=a+(b-a)*Q(j,mesh),a+(b-a)*Q(j+1,mesh)
            cells.append({'a':low,'b':high,'EI':EI,'N':tension(low if upper else high)})
    return cells


def solve(cells):
    local=[dtn(c['EI'],c['N'],c['b']-c['a']) for c in cells]
    diagonal=[];rhs=[]
    for i,(a,b,f) in enumerate(local):
        diagonal.append(a+(local[i+1][0] if i+1<len(local) else I(0)))
        rhs.append(f+(local[i+1][2] if i+1<len(local) else I(0)))
    links=[local[i+1][1] for i in range(len(local)-1)]
    pivots=[];reduced=[]
    for i in range(len(local)):
        d=diagonal[i] if not i else diagonal[i]-links[i-1]*links[i-1]/pivots[-1]
        g=rhs[i] if not i else rhs[i]+links[i-1]*reduced[-1]/pivots[-1]
        if d.lo<=0:raise ValueError('uncertified positive Schur pivot')
        pivots.append(d);reduced.append(g)
    u=[I(0)]*len(local);u[-1]=reduced[-1]/pivots[-1]
    for i in range(len(local)-2,-1,-1):u[i]=(reduced[i]+links[i]*u[i+1])/pivots[i]
    return [I(0)]+u


def dump_kernel(cells,nodes):
    return {'cells':[{k:str(v) for k,v in c.items()} for c in cells],'nodes':[x.dump() for x in nodes]}


def score(kernel,source,slot):
    body=kernel.functional(unpack(source['body']))
    if slot['status']=='SHARP_UNATTAINED_DENSITY_LIMITS':
        F=Q(source['aerodynamic_force_N']);mu=Q(slot['centroid_m']);L=Q(source['sections'][-1]['b'])
        return [body+F*kernel.value(mu),body+F*mu/L*kernel.value(L)]
    return [body+kernel.functional(unpack(slot[key])) for key in ('lower_load','upper_load')]


def published(low,high):
    """Outward1e-12m grid plus one grid unit to verify separate elimination."""
    scale=10**12;a=Q(low)*scale;b=Q(high)*scale
    floor=a.numerator//a.denominator-1
    ceil=-((-b.numerator)//b.denominator)+1
    return [str(Q(floor,scale)),str(Q(ceil,scale))]


def width_status(pair,target=Q(1,100)):
    low,high=map(Q,pair);mid=(low+high)/2
    return 'WITHIN_NUMERICAL_WIDTH_TARGET' if (high-low)/max(abs(mid),Q('1e-12'))<=target else 'UNRESOLVED_NUMERICAL_WIDTH'
