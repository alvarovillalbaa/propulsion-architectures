"""Verify the continuous offset boundary and the angular exclusion directly."""

from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from itertools import combinations
from math import factorial

from run_common_zero import ANCESTOR, require


def chord_numerator(trip, pos, d, offset, shift):
    (p,x),(q,y),(r,z) = trip
    u,v,w = [(speed+b+offset)**2 for speed,b in zip((p,q,r),pos,strict=True)]
    return (w-v)*(x+shift-d)**2+(v-u)*(z+shift-d)**2-(w-u)*(y+shift+d)**2


def coefficient(trip, pos, d):
    base = chord_numerator(trip,pos,d,0,0)
    spin = chord_numerator(trip,pos,d,1,0)-base
    freq = chord_numerator(trip,pos,d,0,1)-base
    both = chord_numerator(trip,pos,d,1,1)-base-spin-freq
    return base,spin,freq,both


def report_sine():
    def atan(x,n):
        return sum((-1)**i*x**(2*i+1)/(2*i+1) for i in range(n))
    upper_pi = 16*atan(Q(1,5),11)-4*atan(Q(1,239),10)
    x = 2*upper_pi/9
    require(0 < x < 1,"monotone sine on the relevant angle interval")
    return sum((-1)**i*x**(2*i+1)/factorial(2*i+1) for i in range(5))


def audit(plan,groups,shared,saved,marker):
    source = defaultdict(list)
    with (ANCESTOR/"observations.csv").open(newline="") as file:
        for rec in csv.DictReader(file,strict=True):
            if rec["mode"] == "1" and rec["observed_Hz"]:
                source[rec["pitch_deg"]].append((int(rec["rpm"]),Q(rec["observed_Hz"])))
    require({p:sorted(rows) for p,rows in source.items()} == groups and all(saved[k] == v for k,v in marker.items()),
            "literal first mode roster and frozen marker")
    d = Q(plan["frequency_halfwidth_Hz"])
    picks = str(plan["active_pitch_deg"]),plan["active_triplet_rpm"]
    active = tuple(row for row in groups[picks[0]] if row[0] in picks[1])
    counts = Counter()
    for arm,wanted in zip(saved["arms"],plan["independent_speed_halfwidth_rpm"],strict=True):
        h = Q(arm["independent_speed_halfwidth_rpm"])
        require(h == Q(wanted),"same speed allowance arm")
        a,b,c,e = coefficient(active,(h,-h,h),d)
        require([[a,b],[c,e]] == [list(map(Q,v)) for v in arm["active_chord_coefficients"]], "direct active bilinear polynomial")
        base = -Q(arm["pure_speed_required_rpm"])
        limit = Q(arm["pure_frequency_required_Hz"])
        require(base < 0 < limit and a+b*base == a+c*limit == 0 and b>0 and max(c,c+e*base)<0,
                "positive full calibration correction frontier")

        def threshold(z):
            require(c+e*z < 0,"frequency offset lowers the active chord excess")
            return -(a+b*z)/(c+e*z)

        trips = [(p,t) for p,rows in groups.items() for t in combinations(rows,3)]
        for (p,tri),card in zip(trips,arm["frontier_witness_certificates"],strict=True):
            shifted = [h if n in (picks[1][0],picks[1][2]) else -h if n == picks[1][1] else Q(0) for n,_ in tri]
            pos = shifted if p == picks[0] else [Q(0)]*3
            require([n for n,_ in tri] == card["triple_rpm"] and int(p) == card["pitch_deg"],"same chord witness role")

            def at(z):
                return -(c+e*z)*chord_numerator(tri,pos,d,z,threshold(z))

            y0,ym,y1 = (at(z) for z in (base,base/2,Q(0)))
            q2 = 2*(y1+y0-2*ym)
            q1 = y1-y0-q2
            hit = -q1/(2*q2) if q2<0 else Q(-1)
            maximum = max(y0,y1,y0+q1*hit+q2*hit**2) if 0<hit<1 else max(y0,y1)
            require(maximum == Q(card["upper"]) <= 0,"normalized quadratic checks the entire tradeoff")
            counts["verified_continuum_chords"] += 1
        for probe,budget in zip(arm["sampled_allowances"],plan["reported_common_speed_allowances_rpm"],strict=True):
            speed = Q(probe["speed_correction_rpm"])
            freq = Q(probe["frequency_correction_Hz"])
            require(probe["common_speed_allowance_rpm"] == budget and speed == max(base,-budget) and freq == threshold(speed),
                    "matching attaining offset on each budget slice")
            for pitch,rows in groups.items():
                corrected = [tuple(map(Q,r)) for r in probe["attaining_first_mode_curves"][pitch]]
                for (n,f),(x,y) in zip(rows,corrected,strict=True):
                    require(x>0 and abs(x-n-speed)<=h and (f+freq-d)**2 <= y <= (f+freq+d)**2,
                            "frequency and speed inside their independent windows")
                for (x,a_),(y,b_),(z,c_) in zip(corrected,corrected[1:],corrected[2:]):
                    require(x<y<z and (b_-a_)*(z*z-y*y) >= (c_-b_)*(y*y-x*x),"same concave witness on each pitch")
                counts["attaining_readings"] += len(corrected)
        joint = arm["shared_pitch_exclusion"]
        angle = plan["angular_witness"]
        p,q = (str(angle[k]) for k in ("higher_speed_pitch_deg","lower_speed_pitch_deg"))
        high,low = (angle[k] for k in ("higher_speed_printed_rpm","lower_speed_printed_rpm"))
        u,v = dict(groups[p])[high],dict(groups[q])[low]
        require(p == "0" and q == "40" and high-h>low+h,"same angular comparison with separated speed windows")
        sine = Q(shared["sin_upper"]["40"])
        require(sine == Q(joint["sine_upper"]) > report_sine(),"strict upper sine bound by alternating series")
        start,stop = plan["shared_pitch_speed_offset_box_rpm"]
        fmin,fmax = map(Q,plan["shared_pitch_frequency_offset_box_Hz"])
        rpm = plan["shared_pitch_speed_partition_rpm"]
        margins = []
        for cell,s in zip(joint["speed_bins"],range(start,stop,rpm),strict=True):
            e_ = min(s+rpm,stop)
            require(cell["speed_offsets_rpm"] == [s,e_],"full speed correction box partition")
            least = max(threshold(s),fmin)
            if least > fmax:
                require(cell["reason"] == "chord_excludes_frequency_box","curvature excludes the whole subinterval")
            else:
                floor = min(Q(3600)*(((u+t-d)/(high+e_+h))**2-((v+t+d)/(low+s-h))**2) for t in (least,fmax))-sine
                require(cell["reason"] == "angular_exclusion" and list(map(Q,cell["remaining_frequency_offsets_Hz"])) == [least,fmax]
                        and floor == Q(cell["angular_margin_lower"]) > 0,"exact angular obstruction throughout the subinterval")
                margins.append(floor)
            counts["shared_pitch_box_cells"] += 1
        require(min(margins) == Q(joint["minimum_angular_margin"]),"same global lower angular margin")
    return {"status":"PASS","counts":dict(counts),"first_mode_rows":sum(map(len,groups.values()))}
