# Partial NASA 6061-T6 material reference v1

This standalone adapter replaces invented density and stiffness inputs with a
small, identified parameter subset from NASA-CR-144074. It supplies a partial
reference card over **0–100 °F** (about **255.372–310.928 K**). It grants no
strength approval: `yield_strength_Pa` and `qualified_allowable_stress_Pa` are
null, and the complete propeller screen rejects the partial card.

From the repository root, without installation:

```sh
PYTHONPATH=successors/nasa6061-reference-v1/src python3.12 -m nasa6061_reference 288.15
PYTHONPATH=successors/nasa6061-reference-v1/src python3.12 -m unittest discover -s successors/nasa6061-reference-v1/tests
python3.12 successors/nasa6061-reference-v1/assess.py --check
```

Python consumers call `nasa6061_reference.evaluate(temperature_K)`. Returned
records contain source-backed `partial_material_card.density_kg_m3` and
`youngs_modulus_Pa`, exact input/parameterization/implementation hashes, the
source citation, and explicit unknown strength/readiness fields. The existing
propeller implementation requires a finite positive yield strength and therefore
rejects direct substitution of this partial card. Consumers may investigate
stiffness or mass; completing strength evidence requires a separately qualified
allowable and an explicit successor parameterization.

## Source and interpretation

[NASA-CR-144074, Table 1](https://ntrs.nasa.gov/api/citations/19760006409/downloads/19760006409.pdf)
(printed page 14; PDF page 19) identifies **6061 T6 aluminum alloy**. It reports
density and modulus at 0 °F as 0.098 lbm/in³ and 10.18 million psi, and at
100 °F as 0.097 lbm/in³ and 9.94 million psi. The table's yield inputs are kept
only as an unqualified reference quantity outside the partial card.
[The transcription audit](transcription-audit.md) explains identity, context,
unit handling and reuse evidence. No report PDF or table image is distributed
in this directory.

The adapter performs **authored linear interpolation** between those two
English-unit knots. This interpolant is a new modeling choice, not a fitted law
provided or validated by the report. Extrapolation is rejected. Exact unit
definitions use 1 lbm = 0.45359237 kg, 1 in = 0.0254 m and standard gravity
9.80665 m/s²; compare [NIST SP 811](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8).
Temperature conversion is `(F-32)*5/9+273.15`. Decimal arithmetic precedes
binary64 output. The printed parenthetical Kelvin values are rounded and are
not used as exact source temperatures. Numerical digits from unit conversion
do not improve the source data's precision or establish uncertainty.

This is a **sourced report parameterization**, not newly measured material data.
Section 2.5 says that the study relied on existing property data. The property
table supplies no qualified stock form, direction, lot, test basis, uncertainty
or rotor allowable. The nearby cylindrical-shell experiment does not supply
those missing qualifications. Reported reference yield, an authored factor and
nominal von Mises stress cannot by themselves establish a rotor design margin.

## Evidence boundary

[The retained assessment](results/reference-assessment.json) evaluates both
source knots and their authored midpoint, and illustrates nominal unprestressed
cantilever compliance under identical assumed geometry/loading. These three
temperatures are deterministic checks, not independent specimens or a holdout.
Seven tests cover independent Decimal conversions, boundary and numeric
rejection, exact record binding, unchanged source identity, and actual consumer
rejection of the incomplete strength card.

Measurement uncertainty, interpolation prediction uncertainty and qualified
allowable remain unknown. No material ranking, fatigue, thermal-gradient,
anisotropic, manufacturing, aircraft, flight or physical qualification follows.
Frozen AE-03 studies and both existing successor models remain unchanged.
The first local assessment is retained; `assess.py --check` only compares it.

The NIST cryogenic fit was considered separately. Its [own project page](https://trc.nist.gov/cryogenics/)
identifies a past SRD origin; this adapter makes no blanket non-SRD reuse claim
and does not copy that database's coefficients or infer its fit error here.
