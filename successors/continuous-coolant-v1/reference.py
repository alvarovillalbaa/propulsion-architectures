"""Separate rational power bounds and Decimal80 thermal comparisons."""

from decimal import Context, Decimal as D, ROUND_FLOOR, ROUND_CEILING, ROUND_HALF_EVEN
from fractions import Fraction as F
import importlib.util
from pathlib import Path


spec=importlib.util.spec_from_file_location('coolant_rational_power',Path(__file__).resolve().parent.parent/'continuous-buffer-energy-v1.0.1/reference.py')
power=importlib.util.module_from_spec(spec);spec.loader.exec_module(power)
DOWN=Context(prec=80,rounding=ROUND_FLOOR);UP=Context(prec=80,rounding=ROUND_CEILING)
NEAR=Context(prec=80,rounding=ROUND_HALF_EVEN)
ZERO=(D(0),D(0));ONE=(D(1),D(1))
QUANTITIES=('maximum_temperature_K','final_temperature_K','coolant_input_J','rejected_heat_J','thermal_change_J','thermal_ledger_residual_J')


def q(value):return power.bounds(F(value))
def add(a,b):return DOWN.add(a[0],b[0]),UP.add(a[1],b[1])
def sub(a,b):return DOWN.subtract(a[0],b[1]),UP.subtract(a[1],b[0])
def mul(a,b):return min(DOWN.multiply(x,y) for x in a for y in b),max(UP.multiply(x,y) for x in a for y in b)
def div(a,b):
    if b[0]<=0:raise ValueError('positive denominator required')
    return mul(a,(DOWN.divide(D(1),b[1]),UP.divide(D(1),b[0])))
def intersect(a,b):
    lo,hi=max(a[0],b[0]),min(a[1],b[1])
    if lo>hi:raise ValueError('reference empty intersection')
    return lo,hi
def nonnegative(a):return max(D(0),a[0]),max(D(0),a[1])


def coefficients(h,capacity,conductance):
    h,capacity,conductance=map(F,(h,capacity,conductance))
    if min(h,capacity,conductance)<=0:raise ValueError('positive coefficients required')
    argument=q(conductance*h/capacity)
    low=NEAR.exp(argument[1].copy_negate());high=NEAR.exp(argument[0].copy_negate())
    decay=intersect((NEAR.next_minus(low),NEAR.next_plus(high)),(D(0),D(1)))
    complement=nonnegative(sub(ONE,decay));k=intersect(div(complement,q(conductance/capacity)),(D(0),q(h)[1]))
    return decay,complement,k,nonnegative(sub(q(h),k))


def step(start,heat,ambient,h,capacity,conductance,w=None):
    w=coefficients(h,capacity,conductance) if w is None else w
    e,c,k,remainder=w;equilibrium=add(q(ambient),div(heat,q(conductance)))
    end=add(mul(e,start),mul(c,equilibrium));integral=add(mul(k,start),mul(remainder,equilibrium))
    rejected=mul(q(conductance),sub(integral,q(F(ambient)*F(h))))
    return end,rejected,(max(start[0],end[0]),max(start[1],end[1]))


def solve(mission,card,rating_value,capacity,conductance,factor):
    maps={k:[(F(x),F(y)) for x,y in v['points']] for k,v in card['efficiency_maps'].items()}
    peak=F(max(max(s['shaft_W']) for s in mission['segments']));rating=F(rating_value)
    ramp=rating*F(card['buffer']['ramp_fraction_per_s']);eta=F(card['buffer']['efficiency']);aux=F(card['auxiliary_fraction'])
    cf=F(card['thermal']['coolant_fraction']);states={'source_ambient':q(mission['segments'][0]['temperature_K']),'hot_320K':q(320)}
    initial=dict(states);maxima=dict(states);rejected={name:ZERO for name in states}
    rect=chem=buffer=ZERO;shaft=F(0);lower=upper=F(0);cells=0
    def demand(a,b):
        lo,hi=sorted((a,b));minimum=maximum=F(1)
        for name in ('transmission','motor','inverter'):
            x,y=power.extrema(maps[name],lo/peak,hi/peak);minimum*=x;maximum*=y
        return lo*(1+aux)/maximum,hi*(1+aux)/minimum
    for segment in mission['segments']:
        duration=F(segment['duration_s']);a,z=map(F,segment['shaft_W']);n=(duration/8).__ceil__()*factor;h=duration/n
        if cells+n>131072:raise ValueError('reference partition budget exceeded')
        w=coefficients(h,capacity,conductance);shaft+=duration*(a+z)/2
        for j in range(n):
            p0=a+(z-a)*j/n;p1=a+(z-a)*(j+1)/n
            d0=demand(p0,p0)[0];d1=demand(p1,p1)[0];dl,du=demand(p0,p1)
            sl=min(lower,d0,rating);su=min(upper,d0,rating);floor=min(dl,rating)
            fl=min(sl,floor);fu=min(du,rating,su+ramp*h)
            el=min(floor,sl+ramp*h);eu=min(d1,rating,su+ramp*h)
            if fl>fu or el>eu:raise ValueError('reference FC contradiction')
            bl=max(F(0),dl-fu)/eta;bu=max(F(0),du-fl)/eta
            emin,emax=power.extrema(maps['converter'],fl/rating,fu/rating);hl,hu=fl/emax,fu/emin
            heat=(q(max(F(0),hl+bl-max(p0,p1))*cf)[0],q(max(F(0),hu+bu-min(p0,p1))*cf)[1])
            rect=add(rect,mul(heat,q(h)));chem=add(chem,(q(hl*h)[0],q(hu*h)[1]));buffer=add(buffer,(q(bl*h)[0],q(bu*h)[1]))
            for name in states:
                ambient=segment['temperature_K'] if name=='source_ambient' else 320
                end,r,peak_box=step(states[name],heat,ambient,h,capacity,conductance,w)
                states[name]=end;rejected[name]=add(rejected[name],r)
                maxima[name]=(max(maxima[name][0],peak_box[0]),max(maxima[name][1],peak_box[1]))
            lower,upper=el,eu;cells+=1
    heat=intersect(rect,mul(nonnegative(sub(add(chem,buffer),q(shaft))),q(cf)))
    result={}
    for name in states:
        stored=mul(q(capacity),sub(states[name],initial[name]));residual=sub(sub(heat,rejected[name]),stored)
        if not residual[0]<=0<=residual[1]:raise ValueError('reference ledger excludes zero')
        result[name]={'bounds':{key:[str(a),str(b)] for key,(a,b) in zip(QUANTITIES,(maxima[name],states[name],heat,rejected[name],stored,residual))}}
    return {'factor':factor,'cells':cells,'conditions':result}
