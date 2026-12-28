"""Capture and replay moment-constrained stationary section load bounds."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path

from balance import integral, run_levels


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SPANWISE = "successors/spanwise-blade-v1"
RECEIPT = OWNER/"docs/results/2026/11-16/spanwise-blade-v1-verification.json"
METHOD = ("README.md","protocol.json","run.py","balance.py","audit.py","tests/test_balance.py")


def need(ok,message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(data):
    return (json.dumps(data,default=str,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def bind(plan):
    need(digest(RECEIPT)==plan["spanwise_receipt_sha256"],"pinned spanwise receipt")
    source = OWNER/SPANWISE/"freeze.json"
    need(digest(source)==plan["spanwise_freeze_sha256"],"pinned spanwise freeze")
    for name,pin in read(source)["source_sha256"].items():
        need(digest(OWNER/name)==pin,f"unchanged spanwise artifact {name}")
    data = json.loads((OWNER/SPANWISE/"examples/beam.json").read_text(),parse_float=Q)
    section, = data["segments"]
    material, = data["materials"]
    need(material["material_id"]==section["material_id"] and material["kind"]=="authored_isotropic_sensitivity",
         "pinned authored material")
    return section,material


def support(plan, pin, section, material):
    r0,r1 = (section[field] for field in ("r_inner_m","r_outer_m"))
    L = r1-r0
    area = section["chord_m"]*section["thickness_m"]
    mass = area*material["density_kg_m3"]*L
    fraction = Q(plan["uniform_nonstructural_mass_over_structural_mass"])
    cap = plan["peak_nonstructural_line_density_over_uniform"]*fraction
    need(plan["peak_nonstructural_line_density_over_uniform"]==2,"half-filled cap")
    outputs = []
    for station in map(Q,plan["stations_normalized_span"]):
        for force,load in (("centrifugal_per_omega_squared",(r0/L,Q(1))),
                           ("mass_proportional_moment_per_acceleration",(-station,Q(1)))):
            base = integral(load,station,Q(1))
            uniform = mass*L*(1+fraction)*base
            for tag,n in plan["moment_arms"].items():
                common = {"station":station,"coefficient":force,"constraints":tag,"uniform_kg_m":uniform}
                if station in (0,1):
                    outputs.append(common|{"minimum_enclosure_kg_m":[uniform,uniform],
                        "maximum_enclosure_kg_m":[uniform,uniform],"levels":[]})
                    continue
                history = run_levels(plan,load,station,n)
                witnessed = max(row["attained"] for row in history)
                enclosure = min(base,*(row["continuous_dual_bound_enclosure"][1] for row in history))
                need(base/2<=witnessed<=enclosure<=base,"continuous endpoints and mirror witness")
                maximum = [mass*L*(base + cap*x) for x in (witnessed,enclosure)]
                minimum = [2*uniform-x for x in reversed(maximum)]
                outputs.append(common|{"minimum_enclosure_kg_m":minimum,"maximum_enclosure_kg_m":maximum,
                    "attainable_increase_fraction":maximum[0]/uniform-1,"possible_increase_upper_fraction":maximum[1]/uniform-1,
                    "levels":history})
    return {"study":plan["study"],"freeze_sha256":pin,
            "source":{"root_m":r0,"span_m":L,"structural_mass_kg":mass,"fixed_nonstructural_mass_kg":mass*fraction,
                      "uniform_centroid_radius_m":r0+L/2,
                      "uniform_total_polar_inertia_kg_m2":mass*(1+fraction)*(r0*r0+r0*L+L*L/3)},
            "rows":outputs}


def manifest(plan):
    return {"study":plan["study"],"before_first_moment_bound_calculation":True,
            "files_sha256":{p:digest(HERE/p) for p in METHOD}}


def verify(plan,pin):
    need(digest(HERE/"freeze.json")==pin and read(HERE/"freeze.json")==manifest(plan),"external pin and unchanged method")


def marker(plan,pin):
    return {"study":plan["study"],"exclusive":True,"freeze_sha256":pin}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("freeze","capture","replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE/"protocol.json")
    source = bind(plan)

    def save(path,value):
        body = encode(value)
        if args.action=="replay":
            need(path.read_bytes()==body,f"exact {path.name} replay")
        else:
            with path.open("xb") as f:
                f.write(body)
        return sha256(body).hexdigest()

    if args.action=="freeze":
        print(save(HERE/"freeze.json",manifest(plan)))
        return
    pin = args.freeze_sha256
    verify(plan,pin)
    folder = HERE/"results"
    if args.action=="capture":
        folder.mkdir()
    save(folder/"first-attempt.json",marker(plan,pin))
    print(json.dumps({"status":"PASS","study_sha256":save(folder/"study.json",support(plan,pin,*source))}))


if __name__=="__main__":
    main()
