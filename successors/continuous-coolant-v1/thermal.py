"""Comparison envelopes for coolant ODE; source power kernel stays frozen."""

import importlib.util
from pathlib import Path
from fractions import Fraction as F
from math import factorial


PARENT=Path(__file__).resolve().parent.parent/'continuous-buffer-energy-v1.0.1'
spec=importlib.util.spec_from_file_location('coolant_power_bounds',PARENT/'enclosure.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
D=b.D
QUANTITIES=('maximum_temperature_K','final_temperature_K','coolant_input_J','rejected_heat_J','thermal_change_J','thermal_ledger_residual_J')


def exponential_negative(argument):
    if argument[0]<0 or argument[0]>argument[1]:raise ValueError('nonnegative ordered exponent required')
    if argument==(D(0),D(0)):return b.ONE
    x=argument;scaling=0
    while x[1]>D('.25'):
        scaling+=1
        if scaling>32:raise ValueError('exponential scaling budget exceeded')
        x=b.div(x,b.point(2))
    term=total=b.ONE
    for n in range(1,41):
        term=b.div(b.mul(b.sub(b.ZERO,term),x),b.point(n));total=b.add(total,term)
    remainder=b.ONE
    for _ in range(41):remainder=b.mul(remainder,(x[1],x[1]))
    remainder=b.div(remainder,b.point(factorial(41)))
    result=b.intersect(b.add(total,(remainder[1].copy_negate(),remainder[1])),(D(0),D(1)))
    for _ in range(scaling):result=b.intersect(b.mul(result,result),(D(0),D(1)))
    return result


def weights(h,capacity,conductance):
    if min(h[0],capacity[0],conductance[0])<=0:raise ValueError('positive thermal coefficients/duration required')
    rate=b.div(conductance,capacity)
    decay=exponential_negative(b.mul(rate,h))
    complement=b.nonnegative(b.sub(b.ONE,decay))
    integral=b.intersect(b.div(complement,rate),(D(0),h[1]))
    remaining=b.nonnegative(b.sub(h,integral))
    return decay,complement,integral,remaining


def step(start,heat,ambient,h,capacity,conductance,coefficients=None):
    if min(start[0],ambient[0])<=0 or heat[0]<0:raise ValueError('positive Kelvin and nonnegative heat required')
    e,one_minus,k,h_minus=weights(h,capacity,conductance) if coefficients is None else coefficients
    equilibrium=b.add(ambient,b.div(heat,conductance))
    end=b.add(b.mul(e,start),b.mul(one_minus,equilibrium))
    integral=b.add(b.mul(k,start),b.mul(h_minus,equilibrium))
    rejected=b.mul(conductance,b.sub(integral,b.mul(ambient,h)))
    stored=b.mul(capacity,b.sub(end,start))
    peak=(max(start[0],end[0]),max(start[1],end[1]))
    return {'end':end,'integral':integral,'rejected':rejected,'stored':stored,'peak':peak}


def solve(mission,card,rating_value,capacity_value,conductance_value,factor,parent_heat_bound):
    maps=b.prepared(card);peak=b.point(max(max(s['shaft_W']) for s in mission['segments']))
    rating=b.point(rating_value);ramp=b.mul(rating,b.point(card['buffer']['ramp_fraction_per_s']))
    eta=b.point(card['buffer']['efficiency']);aux=b.point(card['auxiliary_fraction']);fraction=b.point(card['thermal']['coolant_fraction'])
    capacity=b.point(capacity_value);conductance=b.point(conductance_value)
    states={name:b.point(mission['segments'][0]['temperature_K'] if name=='source_ambient' else 320) for name in ('source_ambient','hot_320K')}
    initial=dict(states);maxima=dict(states);rejected={name:b.ZERO for name in states};heat_energy=b.ZERO
    lower=upper=D(0);cells=0
    for segment in mission['segments']:
        duration=b.point(segment['duration_s']);a,z=map(b.point,segment['shaft_W']);n=(F(segment['duration_s'])/8).__ceil__()*factor
        if cells+n>131072:raise ValueError('thermal partition budget exceeded')
        h=b.div(duration,b.point(n));delta=b.sub(z,a);support=(min(a[0],z[0]),max(a[1],z[1]));w=weights(h,capacity,conductance)
        for j in range(n):
            p0=b.intersect(b.add(a,b.mul(delta,b.div(b.point(j),b.point(n)))),support)
            p1=b.intersect(b.add(a,b.mul(delta,b.div(b.point(j+1),b.point(n)))),support)
            p=(min(p0[0],p1[0]),max(p0[1],p1[1]))
            d0=b.demand(maps,p0,peak,aux);d1=b.demand(maps,p1,peak,aux);d=b.demand(maps,p,peak,aux)
            flow,end,_=b.advance(lower,upper,d0,d1,d,rating,ramp,h)
            stored_power=b.div(b.nonnegative(b.sub(d,flow)),eta)
            chemical=b.div(flow,b.map_range(maps['converter'],b.div(flow,rating)))
            heat=b.mul(b.nonnegative(b.sub(b.add(chemical,stored_power),p)),fraction)
            heat_energy=b.add(heat_energy,b.mul(heat,h))
            for name in states:
                ambient=b.point(segment['temperature_K'] if name=='source_ambient' else 320)
                value=step(states[name],heat,ambient,h,capacity,conductance,w)
                states[name]=value['end'];rejected[name]=b.add(rejected[name],value['rejected'])
                maxima[name]=(max(maxima[name][0],value['peak'][0]),max(maxima[name][1],value['peak'][1]))
            lower,upper=end;cells+=1
    inherited=b.mul(tuple(map(D,parent_heat_bound)),fraction)
    heat_energy=b.intersect(heat_energy,inherited)
    conditions={}
    for name in states:
        stored=b.mul(capacity,b.sub(states[name],initial[name]));residual=b.sub(b.sub(heat_energy,rejected[name]),stored)
        if not residual[0]<=0<=residual[1]:raise ValueError('thermal interval identity excludes zero')
        conditions[name]={'bounds':{key:b.dump(value) for key,value in zip(QUANTITIES,
            (maxima[name],states[name],heat_energy,rejected[name],stored,residual))}}
    return {'factor':factor,'cells':cells,'conditions':conditions}
