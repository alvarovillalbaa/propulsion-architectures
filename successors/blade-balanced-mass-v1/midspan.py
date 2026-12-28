"""Check the sharp midspan result against the frozen numerical enclosures."""

import argparse
from fractions import Fraction as Q
import json
from math import isqrt
from pathlib import Path

from run import HERE, bind, digest, encode, need, read, verify


FREEZE = "6cc3fa0677d604bbfcc92f4ea9a1040077fb82ca01f9f1bd91201fb47a4ea37c"
NUMERICAL = "162f3b7450d13191975c42031d06e540396c58f9569fd7a1fc3454ff75a454b2"


def check(plan,pin):
    verify(plan,FREEZE)
    bind(plan)
    file = HERE/"results/study.json"
    need(digest(file)==NUMERICAL,"pinned first numerical study")
    study = read(file)
    alpha = Q(plan["uniform_nonstructural_mass_over_structural_mass"])
    need(alpha==Q(1,5) and plan["peak_nonstructural_line_density_over_uniform"]==2,
         "same trim normalisation")
    half_width = Q(1,4)
    center_squared = Q(5,16)
    need(2*half_width==Q(1,2) and 2*half_width*center_squared+2*half_width**3/3==Q(1,6)
         and half_width**2<center_squared<(1-half_width)**2,"feasible symmetric band")
    # Integer arithmetic encloses sqrt(5). The proof in midspan.md is exact over the reals.
    scale = 10**30
    lower = isqrt(5*scale*scale)
    upper = lower+1
    root = Q(lower,scale),Q(upper,scale)
    need(root[0]**2<5<root[1]**2,"outward radical enclosure")
    ranges = {"mass_and_balance":(Q(1,12),Q(1,12)),
              "also_polar_inertia":tuple((x-2)/12 for x in root)}
    rows = [r for r in study["rows"] if r["station"]=="1/2" and r["coefficient"]=="mass_proportional_moment_per_acceleration"]
    need({r["constraints"] for r in rows}==ranges.keys(),"both primary moment arms")
    for row in rows:
        lo,hi = ranges[row["constraints"]]
        need(Q(row["attainable_increase_fraction"])<=lo<=hi<=Q(row["possible_increase_upper_fraction"]),
             "sharp solution inside the original certified enclosure")
    return {"study":plan["study"],"stage":"analytic follow-up after numerical capture","method_sha256":pin,
            "numerical_study_sha256":NUMERICAL,"normalized_station":"1/2",
            "exact_maximum_increase_fractions":{"mass_and_balance":"1/12","also_polar_inertia":"(sqrt(5)-2)/12"},
            "radical_interval":root,"maximum_increase_fraction_enclosures":ranges,
            "maximum_density_band_t":{"lower":"(sqrt(5)-1)/4","upper":"(sqrt(5)+1)/4"},
            "complement_gives_equal_decreases":True}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("capture","replay"))
    parser.add_argument("--method-sha256",required=True)
    args = parser.parse_args()
    need(digest(Path(__file__))==args.method_sha256,"unchanged analytic method")
    out = HERE/"results/midspan.json"
    body = encode(check(read(HERE/"protocol.json"),args.method_sha256))
    if args.action=="capture":
        with out.open("xb") as f:
            f.write(body)
    else:
        need(out.read_bytes()==body,"byte-identical midspan replay")
    print(json.dumps({"status":"PASS","study_sha256":digest(out)}))
