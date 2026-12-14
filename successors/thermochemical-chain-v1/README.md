# Thermochemical reference chain v1

This scientific extension consumes four immutable EN-02 reaction artifacts and
calculates a fixed-reference shaft-work, heat, entropy and reactive-inventory
ledger. It adds a real file exchange between independently owned models, without
importing storage-density or changing the frozen AE-03 mission solver/studies.
It is a subledger, not a complete installed propulsion model or aircraft design.

The [producer reference](../../../storage-density/docs/references/standard-thermodynamics-v1.md)
derives water-formation Gibbs energy from one coherent NIST-JANAF dataset at
298.15 K and 100000 Pa. All activities are unity. Its four selected payloads are
under `inputs/en02-standard-thermodynamics-v1/`. The consumer independently
recomputes their reaction enthalpy/entropy/Gibbs work, 2F voltages and complete
mass boundary. `inputs/producer-bindings.json` pins their canonical JSON hashes;
its own raw hash is fixed in the implementation. Case-supplied hashes cannot
override that versioned baseline. Raw copied-file hashes are separately recorded
in `inputs/producer-provenance.json`. Canonical content and raw-file hashes are
different hash scopes. Changing the dataset requires a new consumer version.

The thermodynamic basis follows the DOE/NETL [Fuel Cell Handbook, seventh
edition](https://www.netl.doe.gov/sites/default/files/netl-file/FCHandbook7.pdf),
sections 2.1, 2.3 and 2.4: Gibbs energy limits non-expansion electrical work;
reaction enthalpy supplies electrical output and heat; efficiency needs its
heating-value basis. The numerical source values remain the producer's coherent
JANAF table transcriptions, not rounded handbook constants. The consumer uses
the liquid-water reaction enthalpy for HHV and the ideal-gas-water reaction
enthalpy for LHV, while evaluating the chosen product phase's Gibbs/heat balance.

For completely reacted hydrogen and constant declared fuel-cell efficiency:

- Linear endpoint shaft/auxiliary powers integrate analytically. With drive
  efficiency d, `E_DC = E_shaft/d + E_aux`. The efficiency parameter is gross
  fuel-cell DC output before those explicit loads, not net shaft efficiency.
- Let B be the chosen LHV/HHV energy per mole water. The reaction extent is
  `n = E_DC/(eta*B)`. The model refuses `eta*B > -deltaG_phase`.
- Cell heat rejection is `-n*deltaH_phase-E_DC`. Drive loss and all auxiliary
  energy are also rejected as heat at the 298.15 K reference bath. Therefore
  `-n*deltaH_phase = E_shaft + Q_total`.
- Entropy generation is `Q_total/T0+n*deltaS_phase`, and destroyed exergy is
  `-n*deltaG_phase-E_shaft = T0*S_generated`. These balances are checked with
  exact rational arithmetic before rounded decimal serialization.
- Every consumed oxygen molecule remains visible. Onboard oxygen contributes
  to initial reactive inventory; external pure oxygen contributes to cumulative
  uptake instead. Retained product water contributes to current onboard mass.
  At every endpoint, initial inventory plus external uptake equals current
  inventory plus expelled product. Nonnegative power and constant retention
  make inventory monotone, so its maximum is at an endpoint.

The open-system consequence matters: retaining water with external oxygen can
increase onboard mass while hydrogen decreases. A one-mole-water analytic
fixture starts with 0.00201588 kg hydrogen and ends with 0.01801528 kg retained
water after taking up 0.01599940 kg oxygen. This is a mass balance, not a claim
that a suitable water/oxygen storage system has been designed.

Equal numerical efficiency percentages on LHV and HHV are not equivalent
performance assumptions. The study uses exactly matched DC work per mole
(`eta_LHV=1/2`, `eta_HHV=120913/285830`). Their shaft/chemical/mass outcomes must
agree. The phase choice changes rejected heat by 44004 J per mole water at this
reference state; it does not disappear when efficiency is relabeled.

The [protocol](protocol.json) registers 72 cases over three authored power
profiles, two phases, two oxidizer supply modes, three product-retention
fractions and two equivalent efficiency representations. The
[first study](results/study.json) retains every scheduled result, comparison and
failure. These finite reference calculations create no independent measurements
or new empirical confirmation. Neither the old AE-03 hypotheses nor their
negative findings are reissued.

From this repository, no installation:

```sh
PYTHONPATH=successors/thermochemical-chain-v1 python3.12 -B -m unittest discover -s successors/thermochemical-chain-v1 -v
python3.12 -B successors/thermochemical-chain-v1/study.py --check
python3.12 -B successors/thermochemical-chain-v1/thermochemical_chain.py --case CASE.json --artifacts successors/thermochemical-chain-v1/inputs/en02-standard-thermodynamics-v1 --out NEW-RESULT.json
```

The public Python function is `evaluate(case, artifacts)`. Artifacts map the
four registered IDs to payload objects. `study.cases()` constructs the exact
registered cases from the protocol. The CLI reads explicit local input files
and refuses existing output. Numeric inputs use bounded decimal strings;
dimensionless ratios may also use exact integer numerator/denominator records.
The core uses Fraction arithmetic and a fully specified private 70-digit output
context. Isolated-path, network-denied checks demonstrate no producer package
import; they do not prove a new environment or source export.

The boundary is deliberately specific. It has no 20 K liquid-hydrogen feed
conditioning, actual-air oxygen partial pressure, Nernst correction, startup,
ramp/rating, kinetics, component power density, storage tank/compressor,
coolant/structure mass, volume or reserve model. External oxygen denotes a
standard-state pure-oxygen reservoir, not free processing of air. Ideal-gas
water at this reference state is hypothetical, not stable one-bar steam.
Retained products have no qualified storage-volume model. All rejected heat is
at the reference bath, with no useful-heat credit or cooling-system inference.
Source central values have no uncertainty distribution; arithmetic precision
does not create metrology. Aircraft feasibility remains unknown.

See the [verification record](../../docs/results/2026/11-16/thermochemical-chain-v1-verification.json)
for independent checks, source/input bindings, pre-freeze review corrections,
shared original AE-03 checks and the remaining export gate. Later scientific
changes must preserve the first source/input/result binding and use a successor.

The post-capture [independent arithmetic verifier](../../docs/results/2026/11-16/check_thermochemical_chain_v1.py)
recomputes 3,840 stored quantities without importing either model or the study
runner. Run `python3.12 -B docs/results/2026/11-16/check_thermochemical_chain_v1.py`
from this repository. Its serialization tolerance is numerical, not physical
uncertainty; it also requires the four producer originals for byte comparison.
