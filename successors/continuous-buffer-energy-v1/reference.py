"""Exact-rational local proof equations and separate directed accumulation."""

from decimal import Context, Decimal as D, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F


DOWN=Context(prec=80,rounding=ROUND_FLOOR)
UP=Context(prec=80,rounding=ROUND_CEILING)
KEYS=('dc_demand_J','fc_output_J','converter_input_J','buffer_withdrawn_J','carrier_withdrawn_J','storage_lost_J')


def bounds(q):
    return (DOWN.divide(D(q.numerator),D(q.denominator)),UP.divide(D(q.numerator),D(q.denominator)))


def value(points,x):
    if not 0<=x<=1:raise ValueError('independent map extrapolation')
    for (a,y),(b,z) in zip(points,points[1:]):
        if a<=x<=b:return y+(z-y)*(x-a)/(b-a)
    raise ValueError('map interval absent')


def extrema(points,lo,hi):
    values=[value(points,lo),value(points,hi)]+[y for x,y in points if lo<x<hi]
    return min(values),max(values)


def solve(mission,card,rating_value,factor):
    maps={k:[(F(x),F(y)) for x,y in v['points']] for k,v in card['efficiency_maps'].items()}
    peak=F(max(max(s['shaft_W']) for s in mission['segments']));rating=F(rating_value)
    rate=rating*F(card['buffer']['ramp_fraction_per_s']);eta=F(card['buffer']['efficiency']);aux=F(card['auxiliary_fraction'])
    loss=F(card['carrier']['storage_loss_fraction']);totals={k:(D(0),D(0)) for k in KEYS};lower=upper=F(0);pl=pu=F(0);shaft=F(0);cells=0
    def demand(p0,p1):
        lo,hi=sorted((p0,p1));minimum=maximum=F(1)
        for name in ('transmission','motor','inverter'):
            a,b=extrema(maps[name],lo/peak,hi/peak);minimum*=a;maximum*=b
        return lo*(1+aux)/maximum,hi*(1+aux)/minimum
    for segment in mission['segments']:
        duration=F(segment['duration_s']);a,b=map(F,segment['shaft_W']);n=(duration/8).__ceil__()*factor;h=duration/n
        shaft+=duration*(a+b)/2
        for j in range(n):
            p0=a+(b-a)*j/n;p1=a+(b-a)*(j+1)/n
            d0=demand(p0,p0)[0];d1=demand(p1,p1)[0];dl,du=demand(p0,p1)
            start_l=min(lower,d0,rating);start_u=min(upper,d0,rating)
            tl=min(dl,rating)
            fl=min(start_l,tl);fu=min(du,rating,start_u+rate*h)
            end_l=min(tl,start_l+rate*h);end_u=min(d1,rating,start_u+rate*h)
            if fl>fu or end_l>end_u:raise ValueError('independent state contradiction')
            bl=max(F(0),dl-fu)/eta;bu=max(F(0),du-fl)/eta
            el,eu=extrema(maps['converter'],fl/rating,fu/rating)
            hl,hu=fl/eu,fu/el
            local=((dl,du),(fl,fu),(hl,hu),(bl,bu),(hl/(1-loss),hu/(1-loss)),(hl*loss/(1-loss),hu*loss/(1-loss)))
            for key,(lo,hi) in zip(KEYS,local):
                vlo,vhi=bounds(lo*h)[0],bounds(hi*h)[1];old=totals[key]
                totals[key]=(DOWN.add(old[0],vlo),UP.add(old[1],vhi))
            pl=max(pl,max(F(0),d0-start_u,d1-end_u)/eta);pu=max(pu,bu)
            lower,upper=end_l,end_u;cells+=1
    totals['shaft_J']=bounds(shaft)
    total_in=(DOWN.add(totals['converter_input_J'][0],totals['buffer_withdrawn_J'][0]),
              UP.add(totals['converter_input_J'][1],totals['buffer_withdrawn_J'][1]))
    totals['heat_J']=(max(D(0),DOWN.subtract(total_in[0],totals['shaft_J'][1])),
                      UP.subtract(total_in[1],totals['shaft_J'][0]))
    totals['peak_buffer_stored_W']=(bounds(pl)[0],bounds(pu)[1])
    available=F(card['buffer']['energy_J_kg'])*F(card['buffer']['usable_fraction']);power=F(card['buffer']['power_W_kg'])
    ml=max(bounds(F(totals['buffer_withdrawn_J'][0])/available)[0],bounds(pl/power)[0])
    mu=max(bounds(F(totals['buffer_withdrawn_J'][1])/available)[1],bounds(pu/power)[1])
    totals['required_buffer_mass_kg']=(ml,mu);totals['final_fc_output_W']=(bounds(lower)[0],bounds(upper)[1])
    return {'factor':factor,'cells':cells,'bounds':{k:[str(a),str(b)] for k,(a,b) in totals.items()}}
