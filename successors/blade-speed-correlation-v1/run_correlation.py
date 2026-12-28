"""Separate absolute shaft-speed drift from differences between blade readings."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("blade-reading-budget-v1")
RECEIPT = OWNER/"docs/results/2026/12-02/blade-reading-budget-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"
sys.path.insert(0, str(PARENT))
import run_reading as reading
from run_reading import claim, digest, direct, encode, mismatch, need, read


def bind():
    plan = read(HERE/"protocol.json")
    pin = plan["reading_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned reading-budget verification")
    proof = read(RECEIPT)
    need(proof["status"] == proof["independent_audit"]["status"] == "PASS" and proof["exact_replay"]
         and all(digest(OWNER/p) == h for p, h in proof["files_sha256"].items()), "verified reading-budget study")
    _, settings, bound, roles, previous, _, parent = reading.bind()
    data = PARENT/"results/study.json"
    need(digest(PARENT/"freeze.json") == proof["freeze_sha256"] and read(PARENT/"freeze.json") == parent
         and digest(data) == proof["study_sha256"], "same fixed zero-mismatch witnesses")
    files = ("protocol.json", "README.md", "run_correlation.py", "audit_correlation.py", "tests/test_envelope.py")
    method = {"study": plan["study"], "reading_receipt_sha256": pin,
              "files_sha256": {p: digest(HERE/p) for p in files}}
    return plan, settings, bound, roles, previous, read(data), method


def min_upper_envelope(lines):
    """Minimum of the upper envelope of one or two affine functions on [0, 1]."""
    out = min(max(l[i] for l in lines) for i in (0, 1))
    if len(lines) == 2:
        (a, b), (c, d) = lines
        if (a-c)*(b-d) < 0:
            w = (a-c)/(a-c+d-b)
            out = min(out, a+w*(b-a))
    return out


def bounds(f, a, b, d, cap, pad, domain, high_profile, l, u):
    load = lambda n: f(high_profile+1, min(n+d, cap))
    high_a, high_b = (f(high_profile, n) for n in (a, b))
    low_a, low_b = load(a), load(b)
    upper = min(l*h[1]-u*g[0] for h, g in ((high_a, low_a), (high_b, low_b)))
    high = l*high_a[0], l*high_b[0]
    drift = b*b-a*a
    before, after = max(domain[0], a-pad), min(domain[1], b+pad)
    if a == b or a+d >= cap:
        return min(high)-u*low_a[1], upper
    lines = []
    if before < a:
        slope = (low_a[1]-load(before)[0])/(a*a-before*before)
        lines.append((high[0]-u*low_a[1], high[1]-u*(low_a[1]+max(0, slope)*drift)))
    if b < after:
        slope = (load(after)[0]-low_b[1])/(after*after-b*b)
        lines.append((high[0]-u*(low_b[1]-max(0, slope)*drift), high[1]-u*low_b[1]))
    need(lines, "external support for every nonconstant segment")
    return min_upper_envelope(lines), upper


def enclose(plan, f, band, d, domain, profile, l, u):
    a, b = band
    split = b-d
    segments = [(a, split), (split, b)] if a < split < b else [(a, b)]
    pad = plan["secant_pad_rpm"]
    target = 2*Q(plan["halfwidth_resolution_Hz"])

    def card(x, y):
        return x, y, *bounds(f, x, y, d, b, pad, domain, profile, l, u)

    cover = [card(x, y) for x, y in segments]
    for _ in range(plan["maximum_splits_per_gap"]):
        i = min(range(len(cover)), key=lambda j: cover[j][2])
        a, b_, low, _ = cover[i]
        if min(cell[3] for cell in cover)-low <= target or a == b_:
            break
        middle = (a+b_)/2
        cover[i:i+1] = [card(a, middle), card(middle, b_)]
    low, high = (min(r[i] for r in cover) for i in (2, 3))
    need(low <= high, "ordered minimum gap enclosure")
    return {"cover": cover, "minimum_gap_Hz": [low, high]}


def evaluate(plan, settings, bound, roles, previous, inherited, marker):
    base, inputs, _ = bound
    _, geometry, _, steady, _ = inputs
    pi = tuple(map(Q, steady["pi_enclosure"]))
    factor = geometry["flap_rigidity_N_m2"]/(geometry["structural_line_density_kg_m"]*geometry["span_m"]**4)
    springs = direct.shared.spring_cases(inputs)
    names = previous["profiles"]
    domain = tuple(map(Q, settings["speed_domain_rpm"]))
    rows = []
    for (index, material), old, prior in zip(roles, previous["roles"], inherited["roles"], strict=True):
        solver = direct.DirectStudy(base, springs[index])
        arms = {}
        for mode in settings["gain_modes"]:
            comparison = mismatch.Compare(settings, solver, names, material, old["arms"][mode], mode, factor, pi)
            s, t = map(Q, prior["arms"][mode][0]["witness"]["middle"])
            fixed = ((Q(1), Q(1)), (s, t), (Q(0), Q(0)))
            points = {}

            def f(i, n):
                key = f"{i}:{n}"
                if key not in points:
                    points[key] = comparison.frequency(i, *fixed[i], n)
                return points[key]["Hz"]

            probes = []
            for w in plan["absolute_width_millirpm"]:
                band = comparison.band(w)
                for d0 in plan["maximum_pair_separation_millirpm"]:
                    d = Q(d0, 1000)
                    gaps = [enclose(plan, f, band, d, domain, i, comparison.l, comparison.u) for i in (0, 1)]
                    lo, hi = (min(g["minimum_gap_Hz"][i] for g in gaps)/2 for i in (0, 1))
                    probes.append({"absolute_width_millirpm": w, "maximum_pair_separation_millirpm": d0,
                                   "band_rpm": band, "gaps": gaps, "error_halfwidth_Hz": [lo, hi],
                                   "resolution_met": hi-lo <= Q(plan["halfwidth_resolution_Hz"]),
                                   "strict_status": "attainable" if lo > 0 else "excluded" if hi <= 0 else "unresolved"})
            arms[mode] = {"nominal_speed_rpm": comparison.nominal, "middle": [s, t], "points": points, "probes": probes}
            print(f"Finished {index}/{material} {mode} with {len(points)} modal points", file=sys.stderr, flush=True)
        rows.append({"spring_index": index, "material_ppm": material, "arms": arms})
    return marker | {"profiles": names, "roles": rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, settings, bound, roles, previous, inherited, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh shaft-speed correlation study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned speed-correlation method")
    mark = {"study": plan["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT/"first-attempt.json", OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, mark)
    else:
        need(read(first) == mark and digest(study) == args.study_sha256, "pinned speed-correlation capture")
    if args.action == "audit":
        from audit_correlation import audit
        checked = audit(plan, settings, bound, roles, previous, inherited, read(study), mark)
        sys.stdout.buffer.write(encode(checked | {"study_sha256": args.study_sha256}))
        return
    result = evaluate(plan, settings, bound, roles, previous, inherited, mark)
    if args.action == "capture":
        claim(study, result)
    else:
        need(study.read_bytes() == encode(result), "byte-identical speed-correlation replay")
    print(digest(study))


if __name__ == "__main__":
    main()
