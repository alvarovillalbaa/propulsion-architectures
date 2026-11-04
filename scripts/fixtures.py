"""Create owned T2 fixtures; no manufacturer component maps are represented."""
from copy import deepcopy
from common import write
from propulsion_architectures.model import UNITS, CHAINS


def curve(values):
    pts = [[0, values[0]], [.5, values[1]], [1, values[2]]]
    return {"points": pts, "heldout": [[.25, (values[0]+values[1])/2], [.75, (values[1]+values[2])/2]],
            "source": "Invented piecewise-linear T2 curve v1; held-out points test interpolation only",
            "extrapolation": "reject"}


def card(chain):
    electric = chain in ('battery', 'hydrogen_fc')
    hydrogen = chain.startswith('hydrogen')
    c = {"schema_version": 1, "id": chain+'-v1', "chain": chain, "evidence_class": "synthetic_fixture",
         "provenance": {"source": "AE-03 owned hypothetical T2 fixture v1", "date": "2026-11-04",
                        "parameter_status": "All component numerical values invented; no calibrated data"},
         "units": UNITS, "domain": {"temperature_K": [250, 320], "altitude_m": [0, 8000], "rotation_rad_s": [100, 400]},
         "carrier": {"energy_J_kg": 900000 if chain == 'battery' else 120e6 if hydrogen else 43e6,
                     "density_kg_m3": 1800 if chain == 'battery' else 71 if hydrogen else 800,
                     "usable_fraction": .8 if chain == 'battery' else .95,
                     "storage_loss_fraction": .01 if hydrogen else .002,
                     "basis": "electrical_stored" if chain == 'battery' else "LHV",
                     "conditions": "Hypothetical 288.15 K pack / liquid hydrocarbon at 288.15 K / LH2 at 20 K; no tank pressure model",
                     "tank_kg_per_kg": .12 if chain == 'battery' else 4 if hydrogen else .15,
                     "containment_volume_fraction": .15 if chain == 'battery' else .4 if hydrogen else .1,
                     "degradation_fraction": .08},
         "components": {}, "efficiency_maps": {"transmission": curve([.97,.98,.98]), "propulsive": curve([.7,.8,.82])},
         "ratings": {"continuous_fraction": .9, "transient_seconds": 300, "maximum_W": 5e6, "reference_peak_W": 1e5},
         "auxiliary_fraction": .025 if electric else .018,
         "thermal": {"coolant_fraction": 1 if electric else .3, "rejection_W_kg": 2500,
                     "capacity_J_kg_K": 3000, "maximum_K": 355, "design_delta_K": 45,
                     "sizing_fraction": 1, "density_kg_m3": 650},
         "buffer": {"energy_J_kg": 720000, "power_W_kg": 2000, "efficiency": .96,
                    "usable_fraction": .8, "density_kg_m3": 1600, "ramp_fraction_per_s": .01, "capacity_fraction": 1},
         "compatibility": "unknown: no engine/fuel selected; SAF represents conditional drop-in property variation, not an approval",
         "uncertainty": {"type": "correlated bounded synthetic draws", "scope": "Parameter sensitivity, no empirical confidence"},
         "limitations": ["No physical maps, certification, fuel approval or aircraft installation validation.",
                         "Power-density scaling is hypothetical within declared 5 MW shaft domain."]}
    densities = {"propulsor": 8000, "transmission": 15000, "wiring_controls": 20000, "pumps_compressors": 25000}
    if electric:
        densities.update(motor=5000, inverter=10000)
        c['efficiency_maps'].update(motor=curve([.9,.95,.94]), inverter=curve([.94,.97,.96]))
    if chain != 'battery':
        densities['converter'] = 1200 if chain == 'hydrogen_fc' else 2200
        c['efficiency_maps']['converter'] = curve([.48,.56,.5] if chain == 'hydrogen_fc' else [.22,.32,.30])
    else: c['efficiency_maps']['discharge'] = curve([.97,.97,.96])
    for k, v in densities.items():
        c['components'][k] = {"W_kg": v, "kg_m3": 1400, "rating_basis": "converter_rating" if k in ('converter','pumps_compressors') else "shaft_peak", "source": "Invented T2 power-density fixture v1"}
    if chain == 'saf':
        c['carrier']['energy_J_kg'] *= 1.015
        c['carrier']['density_kg_m3'] *= .98
    return c


def mission(family):
    light = family == 'light'
    peak = 120000 if light else 2*2400*745.699872
    distance = 200000 if light else 1345000 * .5
    speed = 172 * .44704 if light else 130
    payload = 240 if light else 5250
    return {"schema_version": 1, "id": family+'-reference-v1', "family": family, "evidence_class": "synthetic_fixture",
            "source": {"reference": "NASA X-57 Mod IV overview" if light else "ATR 42-600 June 2022 manufacturer sheet",
                       "reference_facts": "two 60 kW cruise motors; 172 mph cruise" if light else "2400 SHP per engine; 5250 kg max payload; 1345 km max-pax range",
                       "source_id": "NASA-X57" if light else "ATR-2022",
                       "assumptions": "Prescribed shaft profile, segment times/fractions, reserves, limits and light payload are research choices; no actual flight trajectory or aircraft replacement sizing"},
            "units": UNITS, "payload_kg": payload, "range_m": distance,
            "system_mass_limit_kg": 650 if light else 6500, "system_volume_limit_m3": 1.5 if light else 16,
            "segments": [
                {"duration_s": 120, "shaft_W": [peak,peak], "temperature_K": 288.15, "altitude_m": 0, "rotation_rad_s": 250, "reserve": False},
                {"duration_s": 480, "shaft_W": [peak*.85,peak*.65], "temperature_K": 283.15, "altitude_m": 1500, "rotation_rad_s": 240, "reserve": False},
                {"duration_s": distance/speed, "shaft_W": [peak*.6,peak*.6], "temperature_K": 273.15, "altitude_m": 2438.4 if light else 5000, "rotation_rad_s": 220, "reserve": False},
                {"duration_s": 300, "shaft_W": [peak*.35,peak*.2], "temperature_K": 288.15, "altitude_m": 1000, "rotation_rad_s": 200, "reserve": False},
                {"duration_s": 900, "shaft_W": [peak*.55,peak*.55], "temperature_K": 288.15, "altitude_m": 1000, "rotation_rad_s": 220, "reserve": True}],
            "limitations": ["Source-anchored synthetic demand envelope; no measured profile or aerodynamic mass feedback.",
                            "Reserve is a flown 900 s scenario, not a regulatory reserve requirement.",
                            "Equal task is prescribed shaft profile and payload; global aircraft feasibility unknown."]}


def main():
    cards = [card(c) for c in CHAINS]
    for c in cards: write('component_cards/'+c['chain']+'.json', c)
    for f in ('light','regional'): write('reference_missions/'+f+'.json', mission(f))
    write('examples/evaluate.json', {'mission': mission('light'), 'card': cards[0], 'options': {'trace': True}})
    write('examples/optimize-buffer.json', {'mission': mission('light'), 'card': cards[3]})
    invalid = deepcopy(cards[0]); invalid['components'].pop('wiring_controls')
    write('tests/fixtures/invalid-card.json', invalid)
    write('runtime-lock.json', {'python': 'CPython 3.11 or 3.12', 'runtime_dependencies': [],
                               'install_required': False, 'network': 'none', 'model_version': '0.1.1'})


if __name__ == '__main__': main()
