"""Prescribed shaft-demand model; no aircraft aerodynamics or build qualification."""
import math

CHAINS = ("battery", "conventional", "saf", "hydrogen_fc", "hydrogen_combustion")
ABLATIONS = ("none", "containment", "thermal_mass", "auxiliaries", "buffer_transients")
UNITS = {"time": "s", "power": "W", "energy": "J", "mass": "kg", "volume": "m3",
         "temperature": "K", "altitude": "m", "rotation": "rad/s"}


def number(value, name, low=0, high=math.inf, inclusive=False):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError(f"{name}: finite number required")
    if (value < low if inclusive else value <= low) or value > high:
        raise ValueError(f"{name}: outside ({low}, {high}]")
    return value


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or set(required) - obj.keys() or obj.keys() - set(required) - set(optional):
        raise ValueError(f"Expected keys {required}; optional {optional}")


def domain(d):
    fields(d, ("temperature_K", "altitude_m", "rotation_rad_s"))
    for key, bounds in d.items():
        if not isinstance(bounds, list) or len(bounds) != 2:
            raise ValueError(f"{key}: two bounds required")
        number(bounds[0], key, -1000, inclusive=True)
        number(bounds[1], key, bounds[0])


def validate_card(c):
    fields(c, ("schema_version", "id", "chain", "evidence_class", "provenance", "units", "carrier",
               "components", "efficiency_maps", "domain", "ratings", "auxiliary_fraction", "thermal",
               "buffer", "uncertainty", "compatibility", "limitations"))
    if c["schema_version"] != 1 or c["chain"] not in CHAINS or c["units"] != UNITS:
        raise ValueError("Unsupported card version, chain or units")
    if c["evidence_class"] != "synthetic_fixture":
        raise ValueError("v1 only qualifies synthetic sensitivity cards")
    if not c["id"] or not c["provenance"] or not c["limitations"] or not c["uncertainty"]:
        raise ValueError("Evidence, uncertainty and limitations required")
    domain(c["domain"])
    carrier = c["carrier"]
    fields(carrier, ("energy_J_kg", "density_kg_m3", "usable_fraction", "storage_loss_fraction", "basis",
                     "conditions", "tank_kg_per_kg", "containment_volume_fraction", "degradation_fraction"))
    for k in ("energy_J_kg", "density_kg_m3", "tank_kg_per_kg", "containment_volume_fraction"):
        number(carrier[k], k)
    number(carrier["usable_fraction"], "usable_fraction", 0, 1)
    for k in ("storage_loss_fraction", "degradation_fraction"):
        number(carrier[k], k, 0, .9, inclusive=True)
    expected = "electrical_stored" if c["chain"] == "battery" else "LHV"
    if carrier["basis"] != expected or not carrier["conditions"]:
        raise ValueError("Explicit electrical/LHV basis and reference conditions required")
    required_roles = {"propulsor", "transmission", "wiring_controls", "pumps_compressors"}
    if c["chain"] in ("battery", "hydrogen_fc"):
        required_roles |= {"motor", "inverter"}
    if c["chain"] != "battery":
        required_roles.add("converter")
    if set(c["components"]) != required_roles:
        raise ValueError("Incomplete component boundary ledger")
    for comp in c["components"].values():
        fields(comp, ("W_kg", "kg_m3", "rating_basis", "source"))
        number(comp["W_kg"], "W_kg"); number(comp["kg_m3"], "kg_m3")
        if comp["rating_basis"] not in ("shaft_peak", "converter_rating") or not comp["source"]:
            raise ValueError("Component rating basis/source required")
    maps = {"transmission", "propulsive"}
    maps |= {"motor", "inverter"} if c["chain"] in ("battery", "hydrogen_fc") else set()
    maps |= {"converter"} if c["chain"] != "battery" else {"discharge"}
    if maps != set(c["efficiency_maps"]):
        raise ValueError("Missing efficiency boundary")
    for name, m in c["efficiency_maps"].items():
        fields(m, ("points", "source", "heldout", "extrapolation"))
        if m["extrapolation"] != "reject" or not m["source"] or len(m["points"]) < 2:
            raise ValueError("Map provenance and rejection policy required")
        prev = -1
        for p in m["points"] + m["heldout"]:
            if not isinstance(p, list) or len(p) != 2:
                raise ValueError("Map point must be [load_fraction, efficiency]")
            number(p[0], name, 0, 1, inclusive=True); number(p[1], name, 0, 1)
        for x, _ in m["points"]:
            if x <= prev: raise ValueError("Map coordinates must increase")
            prev = x
        if m["points"][0][0] != 0 or m["points"][-1][0] != 1:
            raise ValueError("v1 map domain must cover [0,1]")
    fields(c["ratings"], ("continuous_fraction", "transient_seconds", "maximum_W", "reference_peak_W"))
    number(c["ratings"]["continuous_fraction"], "continuous_fraction", 0, 1)
    for k in ("transient_seconds", "maximum_W", "reference_peak_W"):
        number(c["ratings"][k], k)
    number(c["auxiliary_fraction"], "auxiliary_fraction", 0, .3, inclusive=True)
    fields(c["thermal"], ("coolant_fraction", "rejection_W_kg", "capacity_J_kg_K", "maximum_K",
                          "design_delta_K", "sizing_fraction", "density_kg_m3"))
    for k, v in c["thermal"].items(): number(v, k)
    number(c["thermal"]["coolant_fraction"], "coolant_fraction", 0, 1)
    fields(c["buffer"], ("energy_J_kg", "power_W_kg", "efficiency", "usable_fraction", "density_kg_m3",
                         "ramp_fraction_per_s", "capacity_fraction"))
    for k, v in c["buffer"].items(): number(v, k)
    for k in ("efficiency", "usable_fraction", "capacity_fraction"):
        number(c["buffer"][k], k, 0, 1)
    return c


def validate_mission(m):
    fields(m, ("schema_version", "id", "family", "source", "evidence_class", "units", "payload_kg",
               "range_m", "system_mass_limit_kg", "system_volume_limit_m3", "segments", "limitations"))
    if m["schema_version"] != 1 or m["units"] != UNITS or m["evidence_class"] != "synthetic_fixture":
        raise ValueError("Mission version, units or evidence invalid")
    for k in ("payload_kg", "range_m", "system_mass_limit_kg", "system_volume_limit_m3"):
        number(m[k], k)
    if not m["source"] or not m["limitations"] or not 1 <= len(m["segments"]) <= 100:
        raise ValueError("Bounded sourced segments required")
    for s in m["segments"]:
        fields(s, ("duration_s", "shaft_W", "temperature_K", "altitude_m", "rotation_rad_s", "reserve"))
        number(s["duration_s"], "duration_s", 0, 86400)
        number(s["temperature_K"], "temperature_K", 0, 500)
        number(s["altitude_m"], "altitude_m", 0, 20000, inclusive=True)
        number(s["rotation_rad_s"], "rotation_rad_s")
        if not isinstance(s["reserve"], bool) or not isinstance(s["shaft_W"], list) or len(s["shaft_W"]) != 2:
            raise ValueError("Segment needs boolean reserve and two shaft power endpoints")
        for p in s["shaft_W"]: number(p, "shaft_W")
    if not any(s["reserve"] for s in m["segments"]):
        raise ValueError("Explicit reserve segment required")
    return m


def efficiency(card, key, load):
    pts = card["efficiency_maps"][key]["points"]
    if not pts[0][0] <= load <= pts[-1][0]:
        raise ValueError(f"Map extrapolation rejected: {key} {load}")
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if load <= x1: return y0 + (y1 - y0) * (load - x0) / (x1 - x0)
    raise ValueError("Map coordinate not bracketed")


def _unsupported(card, mission):
    for s in mission["segments"]:
        for key in card["domain"]:
            lo, hi = card["domain"][key]
            if not lo <= s[key] <= hi: return f"{key} outside component-map domain"
    if max(max(s["shaft_W"]) for s in mission["segments"]) > card["ratings"]["maximum_W"]:
        return "shaft demand exceeds map scale domain"
    return None


def evaluate(mission, card, *, step_s=30, fc_fraction=.6, ablation="none", trace=False):
    """Size a hypothetical chain to a prescribed mission, including flown reserve.

    Fuel-cell dispatch follows demand up to its rating with a finite upward ramp;
    curtailment is instantaneous. The buffer starts charged and is not recharged.
    Its complete stored-energy contribution is included in source accounting.
    """
    validate_mission(mission); validate_card(card)
    number(step_s, "step_s", 0, 300)
    number(fc_fraction, "fc_fraction", .1, 1)
    if ablation not in ABLATIONS: raise ValueError("Unknown ablation")
    if sum(math.ceil(s["duration_s"] / step_s) for s in mission["segments"]) > 20000:
        raise ValueError("Time-grid budget exceeded")
    reason = _unsupported(card, mission)
    if reason:
        return {"mission_id": mission["id"], "card_id": card["id"], "status": "unsupported",
                "constraints": [reason], "unmet_shaft_J": None, "evidence_class": "synthetic_fixture"}
    chain = card["chain"]; carrier = card["carrier"]; thermal = card["thermal"]; buf = card["buffer"]
    peak = max(max(s["shaft_W"]) for s in mission["segments"])
    electric = chain in ("battery", "hydrogen_fc")
    min_drive = min(y for _, y in card["efficiency_maps"]["transmission"]["points"])
    if electric:
        min_drive *= min(y for _, y in card["efficiency_maps"]["motor"]["points"])
        min_drive *= min(y for _, y in card["efficiency_maps"]["inverter"]["points"])
    aux_fraction = 0 if ablation == "auxiliaries" else card["auxiliary_fraction"]
    upstream_peak = peak / min_drive * (1 + aux_fraction)
    rating = upstream_peak * (fc_fraction if chain == "hydrogen_fc" else 1)
    min_conversion = min(y for _, y in card["efficiency_maps"]["converter" if chain != "battery" else "discharge"]["points"])
    design_waste = upstream_peak / min_conversion - peak
    cooling_rating = design_waste * thermal["coolant_fraction"] * thermal["sizing_fraction"]
    cooling_mass = cooling_rating / thermal["rejection_W_kg"]
    heat_capacity = cooling_mass * thermal["capacity_J_kg_K"]
    conductance = cooling_rating / thermal["design_delta_K"]
    temperature = mission["segments"][0]["temperature_K"]
    fc_previous = 0; elapsed = 0; over_continuous = 0
    totals = dict.fromkeys(("shaft_J", "carrier_input_J", "carrier_withdrawn_J", "storage_lost_J",
                            "buffer_withdrawn_J", "heat_J", "auxiliary_J", "coolant_heat_J", "exhaust_J",
                            "rejected_J", "thermal_change_J", "reserve_shaft_J", "reserve_source_J"), 0.)
    rows = []; constraints = set(); max_temp = temperature; buffer_peak = 0; max_residual = 0
    for segment in mission["segments"]:
        n = math.ceil(segment["duration_s"] / step_s); dt = segment["duration_s"] / n
        for i in range(n):
            power = segment["shaft_W"][0] + (segment["shaft_W"][1] - segment["shaft_W"][0]) * (i + .5) / n
            load = power / peak
            drive = efficiency(card, "transmission", load)
            if electric: drive *= efficiency(card, "motor", load) * efficiency(card, "inverter", load)
            demand = power / drive * (1 + aux_fraction)
            auxiliary = power / drive * aux_fraction
            buffer_W = 0; buffer_peak_interval = 0
            if chain == "hydrogen_fc":
                target = min(demand, rating)
                ramp = rating * buf["ramp_fraction_per_s"]
                if ablation == "buffer_transients" or target <= fc_previous:
                    fc_W = target; fc_next = target
                    fc_start = target
                else:
                    fc_start = fc_previous
                    reach = min(dt, (target - fc_previous) / ramp)
                    fc_next = min(target, fc_previous + ramp * dt)
                    fc_W = (fc_previous + min(target, fc_previous + ramp * reach)) / 2 * reach / dt + target * (dt - reach) / dt
                fc_previous = fc_next
                buffer_W = (demand - fc_W) / buf["efficiency"]
                # A power rating must cover the ramp-start instantaneous demand,
                # while stored energy integrates the average ramp over dt.
                buffer_peak_interval = (demand - fc_start) / buf["efficiency"]
                conversion_load = min(1., fc_W / rating)
                input_W = fc_W / efficiency(card, "converter", conversion_load)
            elif chain == "battery":
                input_W = demand / efficiency(card, "discharge", load)
            else:
                input_W = demand / efficiency(card, "converter", load)
            withdrawn_W = input_W / (1 - carrier["storage_loss_fraction"])
            heat_W = input_W + buffer_W - power
            coolant_W = heat_W * thermal["coolant_fraction"]
            exhaust_W = heat_W - coolant_W
            ambient = segment["temperature_K"]
            next_T = ambient if conductance == 0 else ambient + coolant_W / conductance + (temperature - ambient - coolant_W / conductance) * math.exp(-conductance * dt / heat_capacity)
            delta_U = heat_capacity * (next_T - temperature)
            rejected = coolant_W * dt - delta_U
            source = (withdrawn_W + buffer_W) * dt
            storage_lost = (withdrawn_W - input_W) * dt
            residual = source - (power * dt + exhaust_W * dt + rejected + delta_U + storage_lost)
            max_residual = max(max_residual, abs(residual) / max(1, source))
            values = {"shaft_J": power * dt, "carrier_input_J": input_W * dt,
                      "carrier_withdrawn_J": withdrawn_W * dt, "storage_lost_J": storage_lost,
                      "buffer_withdrawn_J": buffer_W * dt, "heat_J": heat_W * dt,
                      "auxiliary_J": auxiliary * dt, "coolant_heat_J": coolant_W * dt,
                      "exhaust_J": exhaust_W * dt, "rejected_J": rejected, "thermal_change_J": delta_U,
                      "reserve_shaft_J": power * dt if segment["reserve"] else 0,
                      "reserve_source_J": source if segment["reserve"] else 0}
            for k, v in values.items(): totals[k] += v
            buffer_peak = max(buffer_peak, buffer_peak_interval)
            max_temp = max(max_temp, temperature, next_T)
            if max(temperature, next_T) > thermal["maximum_K"]: constraints.add("coolant_temperature")
            if load > card["ratings"]["continuous_fraction"]:
                over_continuous += dt
                if over_continuous > card["ratings"]["transient_seconds"]: constraints.add("continuous_rating_duration")
            else: over_continuous = 0
            if trace:
                rows.append({"t_s": elapsed, "dt_s": dt, "shaft_W": power, "carrier_input_W": input_W,
                             "buffer_withdrawn_W": buffer_W, "source_J": source, "storage_lost_J": storage_lost,
                             "buffer_peak_stored_W": buffer_peak_interval,
                             "exhaust_J": exhaust_W * dt, "rejected_J": rejected, "thermal_change_J": delta_U,
                             "temperature_start_K": temperature, "temperature_end_K": next_T,
                             "auxiliary_W": auxiliary, "reserve": segment["reserve"], "residual_J": residual})
            elapsed += dt; temperature = next_T
    effective_specific = carrier["energy_J_kg"] * carrier["usable_fraction"] * (1 - carrier["degradation_fraction"])
    carrier_mass = totals["carrier_withdrawn_J"] / effective_specific
    containment_mass = 0 if ablation == "containment" else carrier_mass * carrier["tank_kg_per_kg"]
    masses = {"energy_carrier": carrier_mass, "containment_insulation": containment_mass,
              "cooling": 0 if ablation == "thermal_mass" else cooling_mass}
    volumes = {"energy_carrier": carrier_mass / carrier["density_kg_m3"],
               "containment_insulation": 0 if ablation == "containment" else carrier_mass / carrier["density_kg_m3"] * carrier["containment_volume_fraction"],
               "cooling": masses["cooling"] / thermal["density_kg_m3"]}
    for name, comp in card["components"].items():
        basis = peak if comp["rating_basis"] == "shaft_peak" else rating
        masses[name] = basis / comp["W_kg"]
        volumes[name] = masses[name] / comp["kg_m3"]
    required_buffer = max(totals["buffer_withdrawn_J"] / (buf["energy_J_kg"] * buf["usable_fraction"]), buffer_peak / buf["power_W_kg"])
    masses["buffer"] = required_buffer * buf["capacity_fraction"]
    volumes["buffer"] = masses["buffer"] / buf["density_kg_m3"]
    available_buffer_J = masses["buffer"] * buf["energy_J_kg"] * buf["usable_fraction"]
    available_buffer_W = masses["buffer"] * buf["power_W_kg"]
    buffer_shortfall_J = max(0, totals["buffer_withdrawn_J"] - available_buffer_J)
    if buffer_shortfall_J > 1e-6 or buffer_peak > available_buffer_W + 1e-6: constraints.add("buffer_capacity")
    if sum(masses.values()) > mission["system_mass_limit_kg"]: constraints.add("installed_mass")
    if sum(volumes.values()) > mission["system_volume_limit_m3"]: constraints.add("installed_volume")
    source_J = totals["carrier_withdrawn_J"] + totals["buffer_withdrawn_J"]
    result = {"mission_id": mission["id"], "card_id": card["id"], "chain": chain,
              "status": "infeasible" if constraints else "conditional", "constraints": sorted(constraints),
              "evidence_class": "synthetic_fixture", "ablation": ablation, "fc_fraction": fc_fraction,
              "installed_mass_kg": sum(masses.values()), "installed_volume_m3": sum(volumes.values()),
              "mass_ledger_kg": masses, "volume_ledger_m3": volumes, "energy": totals,
              "gross_source_J": source_J, "source_to_shaft_efficiency": totals["shaft_J"] / source_J,
              "propulsive_efficiency": efficiency(card, "propulsive", 1),
              "propulsive_boundary": "shaft input; propulsive efficiency reported separately, not applied to demand",
              "carrier_basis": carrier["basis"], "converter_rating_W": rating,
              "buffer_required_stored_J": totals["buffer_withdrawn_J"], "buffer_available_J": available_buffer_J,
              "buffer_peak_W": buffer_peak, "buffer_available_W": available_buffer_W,
              "unmet_shaft_J": None if "buffer_capacity" in constraints else 0,
              "unmet_buffer_stored_J": buffer_shortfall_J,
              "unmet_buffer_peak_W": max(0, buffer_peak - available_buffer_W),
              "unmet_boundary": "Required sizing trajectory; with deficient buffer, delivery is unsupported and shaft shortfall is unknown",
              "maximum_coolant_K": max_temp, "maximum_normalized_residual": max_residual,
              "unknown_constraints": ["airframe mass feedback", "installation geometry", "fault tolerance", "fuel compatibility approval", "altitude derating within map", "physical component validation"],
              "global_aircraft_feasibility": "unknown"}
    if trace: result["trajectory"] = rows
    return result


def optimize_buffer(mission, card, *, fractions=(.4, .6, .8, 1.), **kwargs):
    if card["chain"] != "hydrogen_fc": raise ValueError("Buffer optimization requires hydrogen_fc")
    if not 1 <= len(fractions) <= 20: raise ValueError("Bounded fraction grid required")
    candidates = [evaluate(mission, card, fc_fraction=f, **kwargs) for f in fractions]
    feasible = [x for x in candidates if x["status"] == "conditional"]
    selected = min(feasible, key=lambda x: x["installed_mass_kg"]) if feasible else None
    return {"selected": selected, "candidates": candidates, "objective": "minimum conditional installed mass on declared fraction grid"}


def pareto(results):
    valid = [r for r in results if r["status"] == "conditional"]
    return [r for r in valid if not any(
        q["installed_mass_kg"] <= r["installed_mass_kg"] and q["gross_source_J"] <= r["gross_source_J"]
        and (q["installed_mass_kg"] < r["installed_mass_kg"] or q["gross_source_J"] < r["gross_source_J"])
        for q in valid)]
