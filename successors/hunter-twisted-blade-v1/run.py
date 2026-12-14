"""Freeze, capture and replay the published twisted-blade benchmark."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from math import fsum, pi, sqrt
from pathlib import Path
import sys

from beam import assemble, modes

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SPECTRAL = "successors/blade-modes-v1/spectral.py"
OUT = HERE / "results"
FREEZE = HERE / "freeze.json"
sys.path.insert(0, str((OWNER / SPECTRAL).parent))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()


def claim(path, value):
    with path.open("xb") as writer:
        writer.write(encode(value))


def records(name):
    with (HERE/name).open(newline="") as reader:
        return list(csv.DictReader(reader, strict=True))


def bind():
    plan = load(HERE/"protocol.json")
    values = records("sections.csv")
    require(len(values) == plan["segments"]+1 and all(int(row["station"]) == i for i,row in enumerate(values)), "full radial station inventory")
    sections = tuple(tuple(float(row[k]) for k in ("mass_kg_m","weak_EI_N_m2","strong_EI_N_m2","twist_deg")) for row in values)
    lbf, inch = 4.4482216152605, 0.0254
    other = tuple((float(row["mass_milli_lbf_s2_in2"])*1e-3*lbf/inch**2,
                   float(row["weak_EI_million_lbf_in2"])*1e6*lbf*inch**2,
                   float(row["strong_EI_million_lbf_in2"])*1e6*lbf*inch**2,
                   float(row["twist_deg"])) for row in values)
    relative = max(abs(a/b-1) for si,en in zip(sections,other) for a,b in zip(si[:3],en[:3]))
    require(relative < .01 and all(m > 0 and strong > weak > 0 for m,weak,strong,_ in sections), "consistent table units")
    observed, controls = [], []
    for r in records("observations.csv"):
        row = {"pitch_deg": int(r["pitch_deg"] or 0), "mode": int(r["mode"]), "rpm": int(r["rpm"]),
               "hunter_calculated_Hz": float(r["hunter_Hz"])}
        if r["observed_Hz"]:
            observed.append(row | {"observed_Hz": float(r["observed_Hz"])})
        else:
            require(not r["pitch_deg"] and row["rpm"] == 0, "source computed-only control")
            controls.append(row)
    counts = Counter((r["pitch_deg"],r["mode"]) for r in observed)
    require(len(controls) == 2 and [r["mode"] for r in controls] == [1,2]
            and [[counts[p,m] for m in (1,2)] for p in plan["pitches_deg"]] == plan["measured_rows_by_pitch_and_mode"]
            and sum(counts.values()) == 23 and len({(r["pitch_deg"],r["mode"],r["rpm"]) for r in observed}) == 23
            and all(r["rpm"] > 0 and r["observed_Hz"] > 0 for r in observed), "complete published measurement roster")
    files = ("protocol.json","sections.csv","observations.csv","beam.py","ritz.py","run.py","audit.py","README.md")
    owner_files = (SPECTRAL,"tools/verify_hunter_twisted_export.py","tools/verify_blade_domain_export.py")
    method = {"study": plan["study"], "files_sha256": {p:digest(HERE/p) for p in files},
              "bound_owner_files_sha256": {p:digest(OWNER/p) for p in owner_files}}
    return plan,sections,other,observed,controls,relative,method


def fixture(plan):
    mu, weak, strong = 4., 180., 18000.
    h = float(plan["station_spacing_m"])
    length = h*plan["segments"]
    roots = (1.875104068711961, 4.694091132974174)
    reference = [t*t*sqrt(weak/mu)/(2*pi*length**2) for t in roots]
    uniform = ((mu,weak,strong,23.),)*(plan["segments"]+1)
    accepted = []
    for sub in plan["elements_per_segment"]:
        value = modes(assemble(uniform,0.,h,0,sub),0,True)
        accepted.append(max(abs(v/e-1) for v,e in zip(value,reference)))
    return accepted


def predictions(plan,profile,observed):
    h,root = map(float,(plan["station_spacing_m"],plan["root_radius_m"]))
    r = observed["mode"]-1
    mesh = []
    for refine in plan["elements_per_segment"]:
        matrix = assemble(profile,root,h,observed["pitch_deg"],refine)
        mesh.append([modes(matrix,observed["rpm"],arm=="rotating_frame")[r] for arm in plan["variants"]])
    return [dict(zip(plan["variants"],[round(v,6) for v in row],strict=True)) for row in mesh]


def summary(rows, plan):
    threshold = float(plan["descriptive_relative_error_threshold"])
    sources = {"hunter": lambda r:r["hunter_calculated_Hz"]}
    sources.update({arm:(lambda r,a=arm:r["meshes"][-1][a]) for arm in plan["variants"]})
    result = {}
    for mode in (1,2):
        result[str(mode)] = {}
        for p in (*plan["pitches_deg"],"all"):
            subset = [r for r in rows if r["mode"] == mode and (p == "all" or r["pitch_deg"] == p)]
            values = {}
            for k,select in sources.items():
                errors = [abs(select(r)/r["observed_Hz"]-1) for r in subset]
                values[k] = {"mean_abs_relative": round(fsum(errors)/len(errors),9),
                             "max_abs_relative": round(max(errors),9),
                             "within_threshold": sum(v <= threshold for v in errors)}
                if mode == 1:
                    values[k]["matched_side_of_shaft_frequency"] = sum(
                        (select(r) > r["rpm"]/60) == (r["observed_Hz"] > r["rpm"]/60) for r in subset)
            result[str(mode)][str(p)] = {"rows":len(subset),"comparison":values}
    return result


def compute(plan,sections,other,obs,controls,relative,mark):
    rows = []
    measured = []
    for r in obs+controls:
        meshes = predictions(plan,sections,r)
        imperial = predictions(plan | {"elements_per_segment":plan["elements_per_segment"][-1:]},other,r)[0]
        row = r | {"meshes":meshes,"converted_imperial_fine":imperial}
        rows.append(row)
        if "observed_Hz" in r:
            measured.append(row)
    check = fixture(plan)
    errors = [abs(r["meshes"][-1][arm]-r["meshes"][-2][arm]) for r in rows for arm in plan["variants"]]
    differences = [abs(r["meshes"][-1][arm]-r["converted_imperial_fine"][arm]) for r in rows for arm in plan["variants"]]
    return mark | {"observations":rows,"summary":summary(measured,plan),
                   "uniform_fixture_max_relative_by_mesh":[round(x,12) for x in check],
                   "uniform_fixture_pass":check[-1] <= float(plan["uniform_fixture_relative_error_max"]),
                   "mesh_refinement_max_Hz":round(max(errors),6),
                   "mesh_refinement_pass":max(errors) <= float(plan["fine_mesh_agreement_Hz"]),
                   "table_conversion_max_relative":round(relative,9),
                   "table_conversion_max_frequency_change_Hz":round(max(differences),6)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan,sections,other,obs,controls,relative,method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh twisted-blade study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(load(FREEZE)==method and digest(FREEZE)==args.freeze_sha256, "pinned twisted-blade freeze")
    mark = {"study":plan["study"],"freeze_sha256":args.freeze_sha256}
    first,result = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,mark)
    else:
        require(digest(result)==args.study_sha256 and load(first)==mark, "pinned twisted-blade outcome")
    if args.action == "audit":
        from audit import verify
        print(encode(verify(plan,sections,obs,controls,mark,load(result)) | {"study_sha256":args.study_sha256}).decode(),end="")
        return
    value = compute(plan,sections,other,obs,controls,relative,mark)
    if args.action == "capture":
        claim(result,value)
    else:
        require(result.read_bytes()==encode(value), "byte-identical twisted-blade replay")
    print(digest(result))


if __name__=="__main__":
    main()
