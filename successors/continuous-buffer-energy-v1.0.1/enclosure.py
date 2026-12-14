"""Directed elementary bounds for continuous ramp dispatch; no point solver."""

from decimal import Context, Decimal as D, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F


LOW=Context(prec=60,rounding=ROUND_FLOOR)
HIGH=Context(prec=60,rounding=ROUND_CEILING)
ZERO=(D(0),D(0));ONE=(D(1),D(1))
ENERGIES=('dc_demand_J','fc_output_J','converter_input_J','buffer_withdrawn_J','carrier_withdrawn_J','storage_lost_J')


def point(value):
    if isinstance(value,bool):raise ValueError('numeric coefficient required')
    x=D.from_float(value) if isinstance(value,float) else D(value)
    if not x.is_finite():raise ValueError('finite coefficient required')
    return (x,x)


def add(a,b):return (LOW.add(a[0],b[0]),HIGH.add(a[1],b[1]))
def sub(a,b):return (LOW.subtract(a[0],b[1]),HIGH.subtract(a[1],b[0]))
def mul(a,b):
    if a[0]>=0 and b[0]>=0:return (LOW.multiply(a[0],b[0]),HIGH.multiply(a[1],b[1]))
    pairs=[(x,y) for x in a for y in b]
    return (min(LOW.multiply(x,y) for x,y in pairs),max(HIGH.multiply(x,y) for x,y in pairs))
def div(a,b):
    if b[0]<=0:raise ValueError('positive denominator interval required')
    return mul(a,(LOW.divide(D(1),b[1]),HIGH.divide(D(1),b[0])))
def intersect(a,b):
    result=(max(a[0],b[0]),min(a[1],b[1]))
    if result[0]>result[1]:raise ValueError('empty enclosure intersection')
    return result
def nonnegative(a):return intersect(a,(D(0),max(D(0),a[1])))
def dump(a):return [str(a[0]),str(a[1])]


def map_range(points,load):
    x=intersect(load,(D(0),D(1)));values=[]
    for (a,y),(b,z) in zip(points,points[1:]):
        lo=max(x[0],a);hi=min(x[1],b)
        if lo>hi:continue
        values.append(add(point(y),mul(sub(point(z),point(y)),div(sub((lo,hi),point(a)),sub(point(b),point(a))))))
    if not values:raise ValueError('map domain missing')
    return intersect((min(v[0] for v in values),max(v[1] for v in values)),
                     (min(y for x,y in points),max(y for x,y in points)))


def prepared(card):
    return {name:[(point(x)[0],point(y)[0]) for x,y in value['points']]
            for name,value in card['efficiency_maps'].items()}


def demand(maps,power,peak,auxiliary):
    drive=ONE
    for name in ('transmission','motor','inverter'):drive=mul(drive,map_range(maps[name],div(power,peak)))
    return div(mul(power,add(ONE,auxiliary)),drive)


def advance(lower,upper,dstart,dend,demand_box,rating,ramp,h):
    l=min(lower,dstart[0],rating[0]);u=min(upper,dstart[1],rating[1])
    target=min(demand_box[0],rating[0])
    flow=(min(l,target),min(demand_box[1],rating[1],HIGH.add(u,HIGH.multiply(ramp[1],h[1]))))
    end=(min(target,LOW.add(l,LOW.multiply(ramp[0],h[0]))),
         min(dend[1],rating[1],HIGH.add(u,HIGH.multiply(ramp[1],h[1]))))
    if min(flow)<0 or flow[0]>flow[1] or end[0]>end[1]:raise ValueError('contradictory continuous state bounds')
    return flow,end,(l,u)


def solve(mission,card,rating_value,factor):
    if card['chain']!='hydrogen_fc' or rating_value<=0 or type(factor) is not int or factor<=0:
        raise ValueError('positive hydrogen-FC rating and integer refinement required')
    maps=prepared(card);peak=point(max(max(s['shaft_W']) for s in mission['segments']))
    rating=point(rating_value);ramp=mul(rating,point(card['buffer']['ramp_fraction_per_s']))
    eta=point(card['buffer']['efficiency']);aux=point(card['auxiliary_fraction']);loss=point(card['carrier']['storage_loss_fraction'])
    total={k:ZERO for k in ENERGIES};shaft=ZERO;peak_bound=ZERO;lower=upper=D(0);cells=0
    for segment in mission['segments']:
        duration=point(segment['duration_s']);a,b=map(point,segment['shaft_W'])
        n=(F(segment['duration_s'])/8).__ceil__()*factor
        if cells+n>131072:raise ValueError('partition resource budget exceeded')
        h=div(duration,point(n));delta=sub(b,a)
        shaft=add(shaft,mul(duration,div(add(a,b),point(2))))
        for j in range(n):
            p0=add(a,mul(delta,div(point(j),point(n))));p1=add(a,mul(delta,div(point(j+1),point(n))))
            # The original real linear ramp is between its declared endpoint values.
            support=(min(a[0],b[0]),max(a[1],b[1]));p0=intersect(p0,support);p1=intersect(p1,support)
            p=(min(p0[0],p1[0]),max(p0[1],p1[1]))
            d0=demand(maps,p0,peak,aux);d1=demand(maps,p1,peak,aux);d=demand(maps,p,peak,aux)
            flow,end,start=advance(lower,upper,d0,d1,d,rating,ramp,h)
            deficit=nonnegative(sub(d,flow));stored=div(deficit,eta)
            conversion=map_range(maps['converter'],div(flow,rating));upstream=div(flow,conversion)
            withdrawn=div(upstream,sub(ONE,loss));lost=div(mul(upstream,loss),sub(ONE,loss))
            for key,value in zip(ENERGIES,(d,flow,upstream,stored,withdrawn,lost)):
                total[key]=add(total[key],mul(value,h))
            witness=div((max(D(0),LOW.subtract(d0[0],start[1]),LOW.subtract(d1[0],end[1])),
                         max(D(0),HIGH.subtract(d0[1],start[0]),HIGH.subtract(d1[1],end[0]))),eta)
            peak_bound=(max(peak_bound[0],witness[0]),max(peak_bound[1],stored[1]))
            lower,upper=end;cells+=1
    total['shaft_J']=shaft
    total['heat_J']=nonnegative(sub(add(total['converter_input_J'],total['buffer_withdrawn_J']),shaft))
    energy_mass=div(total['buffer_withdrawn_J'],mul(point(card['buffer']['energy_J_kg']),point(card['buffer']['usable_fraction'])))
    power_mass=div(peak_bound,point(card['buffer']['power_W_kg']))
    total['peak_buffer_stored_W']=peak_bound
    total['required_buffer_mass_kg']=(max(energy_mass[0],power_mass[0]),max(energy_mass[1],power_mass[1]))
    total['final_fc_output_W']=(lower,upper)
    residual=sub(add(total['carrier_withdrawn_J'],total['buffer_withdrawn_J']),
                 add(add(total['shaft_J'],total['heat_J']),total['storage_lost_J']))
    if not residual[0]<=0<=residual[1]:raise ValueError('energy interval identity excludes zero')
    return {'factor':factor,'cells':cells,'bounds':{k:dump(v) for k,v in total.items()},'ledger_residual_J':dump(residual)}
