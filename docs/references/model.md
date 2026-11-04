# Model and interfaces

Last updated: 2026-11-04

Version 0.1.1 solves **prescribed shaft-power sizing**, not aircraft performance.
`evaluate(mission, card, step_s=30, fc_fraction=.6, ablation='none', trace=False)`
returns required installed mass/volume, energy/heat ledger, reserve use,
constraints and optional interval trajectory. `optimize_buffer` enumerates a
bounded fuel-cell rating grid and selects minimum conditionally feasible mass.
`pareto` minimizes installed mass and gross onboard source withdrawal within one
matched mission. Every result retains `global_aircraft_feasibility: unknown`.

## Inputs and rejection

The JSON examples are complete templates. `validate_card` and `validate_mission`
enforce version 1, exact declared SI units, complete subsystem roles, positive
physical parameters, finite numbers, map coordinates and reference conditions.
Unknown fields are rejected in semantic input objects. Domain payload schemas
in `schemas/` document interchange; semantic validators own numerical meaning.
No runtime network, package, producer checkout or optimizer service is needed.
Malformed inputs raise ValueError; CLI prints an error to stderr and exits 2.

Mission segments prescribe linear shaft-power endpoints, duration, constant
ambient temperature, altitude, rotation speed and whether the segment is reserve.
Midpoint quadrature divides every segment into `ceil(duration/step_s)` steps.
Payload and range identify the common task; neither drives an aerodynamic model.
The range supplies a chosen cruise-duration recipe in fixture generation only.
All branches receive the identical profile. A fixed prescribed power demand
does not account for the heavier powertrain's increased required aircraft power.

Efficiency curves interpolate linearly in shaft load fraction (converter output
fraction for fuel cells). Maps reject extrapolation and have declared temperature,
altitude, rotation and power-scale domains. Within those domains the model has
no altitude/temperature efficiency correction: this is an explicit hypothetical
constant-environment map assumption, not validated derating. Continuous shaft
rating is a fraction of sized peak; uninterrupted overrating time is limited.

## Equations and complete boundary

Let P be shaft demand and D the product of transmission, and for electric chains,
motor and inverter efficiencies. Upstream demand is `P/D*(1+a)`, with auxiliary
fraction a. Auxiliaries dissipate inside the energy boundary. Propulsive efficiency
is named separately; it does not multiply the shaft demand or chemical efficiency.

Battery: upstream demand divided by discharge efficiency. Combustion: upstream
demand divided by converter LHV efficiency. Conventional and conditional SAF
share precisely the same engine/transmission cards; SAF varies carrier energy
and density only. No selected fuel, blend, piston/turbine compatibility approval
or current fuel standard is asserted. Hydrogen combustion remains conceptual.

Fuel cell: electrical rating is `fc_fraction * peak_upstream_requirement`.
Dispatch follows upstream demand capped at rating. Upward response is rate limited
from a stopped initial state; downward curtailment is instantaneous. Integrate
the linear ramp analytically within each constant-midpoint interval. The buffer
supplies all remaining DC demand divided by buffer discharge efficiency. It
starts charged, does not recharge and ends with its declared unusable fraction.
There is no assumption of charge-sustaining flight: buffer withdrawal is an
explicit second onboard energy source. Fixed and grid-optimized rating fractions
use identical dispatch. Buffer-transient ablation removes upward ramp delay only;
it retains steady power deficits.

Carrier withdrawal is converter input divided by `1-storage_loss_fraction`.
The lost fraction is vented/leaked energy, never counted as useful energy or heat.
Required total carrier mass is withdrawal divided by
`energy_J_kg * usable_fraction * (1-degradation_fraction)`. This leaves inaccessible
energy onboard; gross withdrawal is not initial stored energy. Fuel energy is
explicitly LHV; electrical storage is a distinct basis. Fuel density is at the
declared conditions. Hydrogen storage assumes illustrative liquid conditions,
with containment/insulation mass proportional to loaded carrier and a separate
volume overhead. No pressurization or cryogenic feed model is represented.

Buffer mass is the maximum of mission stored-energy requirement divided by
usable specific energy and instantaneous peak stored-power requirement divided
by power density. At the start of the upward ramp the buffer supports the whole
DC demand; its power rating is never the interval-average energy draw. Version
0.1.0 underestimated that peak and its v1 study is superseded; original source
and outcomes remain replayable in `experiments/history/v1-source.tar.gz`.
`capacity_fraction` can deliberately supply less and flags unmet buffer
energy/power. Such results are infeasible; `unmet_shaft_J` is unknown because no
faulted-delivery dynamics are qualified. `unmet_buffer_stored_J` is explicit.
All energy trajectories are **required-sizing trajectories**, not a delivered
trajectory when constraints fail. No unmodeled source fills an energy deficit.

Waste power equals converter input plus stored-buffer withdrawal minus shaft
power; this includes drive, conversion, buffer and auxiliary losses. A declared
fraction heats coolant and the rest is exhaust/other rejected heat. Cooling mass
is rated coolant rejection divided by specific rejection; rating derives from
worst tabulated conversion/drive efficiencies and a declared sizing fraction.
Conductance UA is rating/design_delta_K and C is cooling mass times specific
heat capacity. Integrate exactly for constant heat and ambient:
`T1=Tamb+Q/UA+(T0-Tamb-Q/UA)*exp(-UA*dt/C)`.
Stored thermal change is `C*(T1-T0)`; rejected heat is `Q*dt-stored_change`.
Both endpoints are checked against coolant maximum. Ambient changes may cause
negative rejection (environmental heat input), which is retained with its sign.
Per interval and globally:
`carrier_withdrawn + buffer_withdrawn = shaft + exhaust + rejected + thermal_change + storage_lost`.

Mass/volume ledgers include carrier, containment/insulation, buffer, converter,
motor/inverter where applicable, propulsor, transmission, wiring/controls,
pumps/compressors and cooling. Power-density scalings use an explicit shaft-peak
or converter-rating basis. These scalings are invented, not commercial data.
Reported constraints include installation mass/volume, temperature, rating time
and buffer adequacy. `conditional` means only these model inequalities pass.

## Study interventions and proof limits

Containment and thermal-mass ablations omit their bookkeeping mass/volume while
retaining the nominal energy/thermal physics. They intentionally expose an
incomplete boundary and cannot be promoted as feasible installation designs.
Auxiliary ablation reruns energy and sizing with zero auxiliary fraction. Each
is isolated. Future maturity improves storage/power density while jointly
reducing converter efficiency and worsening cooling mass; it is a correlated
speculative trade, labeled separately from the common baseline.

Independent Decimal ledgers check mass/energy; constant cases check analytic
values. A 0.1% energy/mass gate and 1% step-refinement energy gate are numerical
verification tolerances, unrelated to aircraft accuracy. Held-out interpolated
points verify code against the fixture curve, not measured equipment. Mission
families held out of pilot check robustness without fitting any surrogate.
Time intervals are never independent experimental units. Human scientific
review is deferred by the user's instruction; empirical validation is absent.
